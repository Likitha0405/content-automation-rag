import re
import time
from collections import defaultdict, deque

from pydantic import ValidationError
from sqlalchemy.orm import Session

from app.core.errors import ServiceError
from app.core.platforms import PLATFORMS, clean_hashtags, compose, post_length
from app.models import User
from app.schemas.content import AiResult, GenerateRequest
from app.services import gemini_service, retrieval_service
from app.services.content_prompts import CONTENT_SYSTEM_INSTRUCTION, build_content_prompt
from app.services.context_service import build_context

LIMIT_PER_MINUTE = 5
_recent: dict[int, deque] = defaultdict(deque)  # resets when the server restarts


def check_rate_limit(user_id: int) -> None:
    now, calls = time.monotonic(), _recent[user_id]
    while calls and now - calls[0] > 60:
        calls.popleft()
    if len(calls) >= LIMIT_PER_MINUTE:
        raise ServiceError(429, "Too many generations. Wait a minute and try again")
    calls.append(now)


def _find_passages(db, actor, data: GenerateRequest):
    topic = retrieval_service.search(db, actor, data.topic, 4, data.document_id)
    if not topic:
        return []
    voice = retrieval_service.search(db, actor, "brand voice and tone", 2, data.document_id)
    merged = []
    for result in topic[:3] + voice[:1] + topic[3:] + voice[1:]:
        if not retrieval_service._is_duplicate(result.content, merged):
            merged.append(result)
    return merged


def _unsupported_numbers(text: str, facts: str) -> list[str]:
    def numbers(value):
        return {n.replace(",", "").rstrip(".") for n in re.findall(r"\d[\d,.]*", value)}
    return sorted(numbers(text) - numbers(facts))


def generate_content(db: Session, actor: User, data: GenerateRequest) -> dict:
    platform = PLATFORMS[data.platform]
    passages = _find_passages(db, actor, data)
    context, sources = build_context(passages)
    facts = " ".join(p.content for p in passages)
    db.close()  # free the connection while waiting for Gemini

    response = {"platform": data.platform, "content_type": data.content_type,
                "character_limit": platform.max_chars, "generated_content": [], "sources": []}
    if not sources:
        response["message"] = ("Your documents have nothing relevant on this topic. "
                               "Change the topic or upload a document")
        return response

    check_rate_limit(actor.id)
    raw = gemini_service.generate(
        CONTENT_SYSTEM_INSTRUCTION,
        build_content_prompt(platform, data.model_dump(), context),
        schema=AiResult, max_tokens=8192,
    )
    try:
        result = AiResult.model_validate_json(raw)
    except ValidationError:
        raise ServiceError(502, "The AI reply was incomplete. Try again")

    for item in result.variations[:data.variations]:
        tags = clean_hashtags(item.hashtags, platform.max_hashtags)
        full = compose(item.content, item.call_to_action, tags)
        length = post_length(data.platform, full)
        warnings = []
        if length > platform.max_chars:
            warnings.append(f"Too long for {platform.name}. Shorten it before saving")
        unknown = _unsupported_numbers(f"{item.headline} {full}", facts)
        if unknown:
            warnings.append(f"Check these numbers, not found in your documents: {', '.join(unknown)}")
        response["generated_content"].append(
            {**item.model_dump(), "hashtags": tags, "character_count": length,
             "within_limit": length <= platform.max_chars, "warnings": warnings})

    response["sources"] = [
        {"number": s["number"], "document_id": s["document_id"], "document_name": s["filename"],
         "chunk_id": s["chunk_id"], "page_number": s["page_number"],
         "relevance": round(s["distance"], 3)} for s in sources]
    note = result.missing_information.strip()
    response["message"] = "" if note.lower().rstrip(".") in ("none", "n/a") else note
    return response
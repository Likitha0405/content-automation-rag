from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.errors import ServiceError
from app.core.permissions import has_permission
from app.core.platforms import PLATFORMS, clean_hashtags, compose, post_length
from app.models import Document, DocumentChunk, GeneratedContent, User
from app.services import document_service


def _to_dict(draft: GeneratedContent) -> dict:
    return {"id": draft.id, "platform": draft.platform, "topic": draft.topic,
            "headline": draft.headline or "", "content": draft.body,
            "hashtags": (draft.hashtags or "").split(), "call_to_action": draft.call_to_action or "",
            "status": draft.status, "sources": draft.sources, "created_at": draft.created_at}


def _verified_sources(db: Session, actor: User, chunk_ids: list[int]) -> list[dict]:
    """Look sources up ourselves, so the browser cannot invent them."""
    wanted = list(dict.fromkeys(chunk_ids))
    rows = db.execute(
        select(DocumentChunk.id, Document.id, Document.filename, DocumentChunk.page_number)
        .join(Document, Document.id == DocumentChunk.document_id)
        .where(DocumentChunk.id.in_(wanted), *document_service._visible(actor))
    ).all()
    if len(rows) != len(wanted):
        raise ServiceError(422, "Some sources are no longer available. Generate again")
    return [{"chunk_id": c, "document_id": d, "document_name": n, "page_number": p}
            for c, d, n, p in rows]


def save_draft(db: Session, actor: User, data) -> dict:
    platform = PLATFORMS[data.platform]
    tags = clean_hashtags(data.hashtags, platform.max_hashtags)
    full = compose(data.content, data.call_to_action, tags)
    if post_length(data.platform, full) > platform.max_chars:
        raise ServiceError(422, f"Too long for {platform.name}. The limit is {platform.max_chars}")
    draft = GeneratedContent(
        team_id=actor.team_id, created_by=actor.id, platform=data.platform,
        content_type=data.content_type, tone=data.tone, topic=data.topic,
        objective=data.objective, audience=data.audience, headline=data.headline,
        body=data.content.strip(), hashtags=" ".join(tags), call_to_action=data.call_to_action,
        sources=_verified_sources(db, actor, data.source_chunk_ids), status="draft",
        original_body=data.original_content.strip() or data.content.strip(),
    )
    db.add(draft)
    db.commit()
    db.refresh(draft)
    return _to_dict(draft)


def list_drafts(db: Session, actor: User, page: int, size: int) -> dict:
    filters = [GeneratedContent.team_id == actor.team_id, GeneratedContent.status == "draft"]
    if not has_permission(actor.role, "content:approve"):  # editors see only their own
        filters.append(GeneratedContent.created_by == actor.id)
    total = db.scalar(select(func.count(GeneratedContent.id)).where(*filters))
    drafts = db.scalars(select(GeneratedContent).where(*filters)
                        .order_by(GeneratedContent.id.desc())
                        .offset((page - 1) * size).limit(size)).all()
    return {"items": [_to_dict(d) for d in drafts], "total": total}
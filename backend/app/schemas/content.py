from typing import Annotated, Literal

from pydantic import BaseModel, Field, StringConstraints

from app.schemas.ai import ChatSource
from datetime import datetime

PlatformKey = Literal["instagram", "facebook", "linkedin", "x"]
Objective = Literal["brand_awareness", "product_promotion", "educational", "engagement",
                    "product_announcement", "informational"]
Tone = Literal["professional", "friendly", "informative", "creative", "conversational", "persuasive"]
ContentType = Literal["promotional_post", "educational_post", "product_description",
                      "brand_story", "announcement", "faq_post"]
Topic = Annotated[str, StringConstraints(strip_whitespace=True, min_length=3, max_length=200)]


class GenerateRequest(BaseModel):
    platform: PlatformKey
    topic: Topic
    objective: Objective
    audience: str = Field("", max_length=200)
    tone: Tone
    content_type: ContentType
    instructions: str = Field("", max_length=500)
    document_id: int | None = Field(None, gt=0, le=2147483647)
    variations: int = Field(1, ge=1, le=3)


# The shape we ask Gemini to return
class AiVariation(BaseModel):
    headline: str
    content: str
    hashtags: list[str]
    call_to_action: str


class AiResult(BaseModel):
    variations: list[AiVariation]
    missing_information: str


class GeneratedItem(AiVariation):
    character_count: int
    within_limit: bool
    warnings: list[str]


class GenerateResponse(BaseModel):
    success: bool = True
    platform: str
    content_type: str
    character_limit: int
    generated_content: list[GeneratedItem]
    sources: list[ChatSource]
    message: str

class DraftCreate(BaseModel):
    platform: PlatformKey
    topic: Topic
    objective: Objective
    audience: str = Field("", max_length=200)
    tone: Tone
    content_type: ContentType
    headline: str = Field("", max_length=200)
    content: str = Field(min_length=1, max_length=6000)
    hashtags: list[str] = Field(default_factory=list, max_length=10)
    call_to_action: str = Field("", max_length=500)
    source_chunk_ids: list[int] = Field(min_length=1, max_length=10)


class DraftOut(BaseModel):
    id: int
    platform: str
    topic: str
    headline: str
    content: str
    hashtags: list[str]
    call_to_action: str
    status: str
    sources: list[dict]
    created_at: datetime


class DraftList(BaseModel):
    items: list[DraftOut]
    total: int
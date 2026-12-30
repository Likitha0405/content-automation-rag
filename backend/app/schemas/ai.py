from typing import Annotated

from pydantic import BaseModel, Field, StringConstraints

Question = Annotated[str, StringConstraints(strip_whitespace=True, min_length=3, max_length=500)]


class ChatRequest(BaseModel):
    question: Question
    top_k: int | None = Field(None, ge=1, le=10)
    document_id: int | None = Field(None, gt=0, le=2147483647)


class ChatSource(BaseModel):
    number: int  # matches [1], [2] in the answer
    document_id: int
    document_name: str
    chunk_id: int
    page_number: int | None
    relevance: float  # cosine distance: lower is closer


class ChatResponse(BaseModel):
    success: bool = True
    question: str
    answer: str
    sources: list[ChatSource]
    context_used: bool
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, StringConstraints

Query = Annotated[str, StringConstraints(strip_whitespace=True, min_length=3, max_length=500)]


class SearchRequest(BaseModel):
    query: Query
    document_id: int | None = Field(None, gt=0, le=2147483647)
    top_k: int | None = Field(None, ge=1, le=10)


class SearchResult(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    chunk_id: int
    document_id: int
    filename: str
    page_number: int | None
    content: str
    distance: float


class SearchResponse(BaseModel):
    query: str
    count: int
    results: list[SearchResult]


class Source(BaseModel):
    number: int
    document_id: int
    chunk_id: int
    filename: str
    page_number: int | None
    distance: float


class RagResponse(BaseModel):
    query: str
    status: str
    message: str
    context: str
    sources: list[Source]
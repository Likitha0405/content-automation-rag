from datetime import datetime

from pydantic import BaseModel, ConfigDict


class DocumentOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    filename: str
    file_type: str
    size_bytes: int
    status: str
    error_message: str | None
    created_at: datetime
    chunk_count: int


class DocumentDetail(DocumentOut):
    character_count: int
    word_count: int


class DocumentText(BaseModel):
    id: int
    text: str


class DocumentList(BaseModel):
    items: list[DocumentOut]
    total: int
    page: int
    page_size: int

class ProcessingInfo(BaseModel):
    id: int
    status: str
    chunk_count: int
    embedding_model: str | None
    error_message: str | None
    updated_at: datetime


class ChunkOut(BaseModel):  # the embedding is deliberately left out
    model_config = ConfigDict(from_attributes=True)

    id: int
    chunk_index: int
    page_number: int | None
    content: str
    char_count: int
    embedding_model: str | None
    created_at: datetime


class ChunkList(BaseModel):
    items: list[ChunkOut]
    total: int
    page: int
    page_size: int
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
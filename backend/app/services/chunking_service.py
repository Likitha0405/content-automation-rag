from dataclasses import dataclass

from langchain_text_splitters import RecursiveCharacterTextSplitter

from app.core.config import get_settings


@dataclass
class Chunk:
    text: str
    page_number: int | None


def split_text(text: str, file_type: str) -> list[Chunk]:
    settings = get_settings()
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=settings.chunk_size,
        chunk_overlap=settings.chunk_overlap,
        # try paragraphs first, then lines, sentences and words
        separators=["\n\n", "\n", ". ", "? ", "! ", " ", ""],
        keep_separator="end",
    )
    is_pdf = file_type == "pdf"
    pages = text.split("\f") if is_pdf else [text]
    return [
        Chunk(piece, number if is_pdf else None)
        for number, page in enumerate(pages, start=1)
        for piece in splitter.split_text(page)
        if piece.strip()
    ]
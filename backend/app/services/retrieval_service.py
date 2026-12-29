import logging
from dataclasses import dataclass

from sqlalchemy import func, literal_column, or_, select
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.errors import ServiceError
from app.models import Document, DocumentChunk, User
from app.services import document_service
from app.services.embedding_service import embed_texts

logger = logging.getLogger("app.retrieval")


@dataclass
class Result:
    chunk_id: int
    document_id: int
    filename: str
    page_number: int | None
    content: str
    distance: float  # cosine distance: lower is closer


def embed_query(query: str) -> list[float]:
    """Uses the same model as the document chunks."""
    query = " ".join(query.split())
    if not 3 <= len(query) <= 500:
        raise ServiceError(422, "Enter a question of 3 to 500 characters")
    try:
        return embed_texts([query])[0]
    except Exception as error:
        logger.error("Query embedding failed: %s", type(error).__name__)
        raise ServiceError(503, "Search is unavailable. Try again")


def _is_duplicate(text: str, kept: list[Result]) -> bool:
    words = set(text.lower().split())
    for result in kept:
        other = set(result.content.lower().split())
        smaller = min(len(words), len(other))
        if smaller and len(words & other) / smaller >= 0.8:
            return True
    return False


def search(db: Session, actor: User, query: str, top_k: int | None = None,
           document_id: int | None = None, max_distance: float | None = None) -> list[Result]:
    settings = get_settings()
    top_k = top_k or settings.search_top_k
    if max_distance is None:
        max_distance = settings.search_max_distance

    if document_id:  # gives 404 if this user may not see it
        document_service.get_document(db, actor, document_id)

    distance = DocumentChunk.embedding.cosine_distance(embed_query(query))
    english = literal_column("'english'")
    keyword_match = func.to_tsvector(english, DocumentChunk.content).op("@@")(
        func.plainto_tsquery(english, query)
    )
    statement = (
        select(DocumentChunk.id, Document.id, Document.filename,
               DocumentChunk.page_number, DocumentChunk.content, distance)
        .join(Document, Document.id == DocumentChunk.document_id)
        .where(
            *document_service._visible(actor),  # ownership is part of the query
            Document.status == "ready",
            DocumentChunk.embedding_model == settings.embedding_model,
            or_(distance <= max_distance, keyword_match),
        )
        .order_by(distance)
        .limit(top_k * 4)  # extra rows, because duplicates are removed below
    )
    if document_id:
        statement = statement.where(Document.id == document_id)

    results: list[Result] = []
    for row in db.execute(statement):
        if not _is_duplicate(row[4], results):
            results.append(Result(*row))
        if len(results) == top_k:
            break
    return results
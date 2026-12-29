import logging

from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.errors import ServiceError
from app.models import Document, DocumentChunk
from app.services.chunking_service import split_text
from app.services.embedding_service import embed_texts
from app.services.extractors import ExtractionError, extract_text
from app.services.storage import storage

logger = logging.getLogger("app.processing")


def _set_status(db: Session, document: Document, status: str) -> None:
    document.status = status
    db.commit()


def process_document(db: Session, document: Document) -> None:
    had_chunks = bool(document.chunk_count)
    try:
        _set_status(db, document, "extracting")
        text = document.extracted_text
        if not text:
            text = extract_text(storage.read(document.storage_key), document.file_type)
            document.extracted_text = text

        _set_status(db, document, "chunking")
        chunks = split_text(text, document.file_type)
        if not chunks:
            raise ExtractionError("No text to process")

        _set_status(db, document, "embedding")
        vectors = embed_texts([chunk.text for chunk in chunks])

        # Replace old chunks in ONE transaction; the lock stops two runs overlapping
        locked = db.scalar(
            select(Document.id).where(Document.id == document.id).with_for_update()
        )
        if locked is None:
            raise ServiceError(404, "Document not found")
        db.execute(delete(DocumentChunk).where(DocumentChunk.document_id == document.id))
        model = get_settings().embedding_model
        db.add_all(
            DocumentChunk(
                document_id=document.id, user_id=document.uploaded_by, chunk_index=index,
                page_number=chunk.page_number, content=chunk.text, embedding=vector,
                char_count=len(chunk.text), embedding_model=model,
            )
            for index, (chunk, vector) in enumerate(zip(chunks, vectors))
        )
        document.status, document.error_message = "ready", None
        db.commit()
    except ServiceError:
        db.rollback()
        raise
    except Exception as error:
        db.rollback()
        reason = str(error) if isinstance(error, ExtractionError) else "Processing failed. Try again"
        logger.warning("Processing failed: %s", type(error).__name__)
        document.status = "ready" if had_chunks else "failed"
        document.error_message = (
            f"Reprocessing failed, earlier chunks kept: {reason}" if had_chunks else reason
        )
        db.commit()
    db.refresh(document)
from typing import Literal

from fastapi import APIRouter, Depends, File, Path, Query, UploadFile
from sqlalchemy.orm import Session

from app.api.dependencies import require_permission
from app.core.config import get_settings
from app.core.database import get_db
from app.models import User
from app.schemas.document import DocumentDetail, DocumentList, DocumentOut, DocumentText
from app.services import document_service
from sqlalchemy import select

from app.models import DocumentChunk
from app.schemas.document import ChunkList, ProcessingInfo
from app.services.processing_service import process_document

router = APIRouter(prefix="/documents", tags=["Documents"])
writer = require_permission("documents:write")
DocumentId = Path(gt=0, le=2147483647)


@router.post("/upload", response_model=DocumentOut, status_code=201)
def upload(file: UploadFile = File(...), actor: User = Depends(writer),
           db: Session = Depends(get_db)):
    limit = get_settings().max_upload_mb * 1024 * 1024
    data = file.file.read(limit + 1)  # never read more than we accept
    return document_service.upload(db, actor, file.filename or "", file.content_type, data)


@router.get("", response_model=DocumentList)
def list_documents(file_type: Literal["pdf", "docx", "txt"] | None = None,
                   status: Literal["uploaded", "processing", "ready", "failed"] | None = None,
                   page: int = Query(1, ge=1, le=10000), page_size: int = Query(10, ge=1, le=50),
                   actor: User = Depends(writer), db: Session = Depends(get_db)):
    items, total = document_service.list_documents(db, actor, file_type, status, page, page_size)
    return {"items": items, "total": total, "page": page, "page_size": page_size}


@router.get("/{document_id}", response_model=DocumentDetail)
def read_document(document_id: int = DocumentId, actor: User = Depends(writer),
                  db: Session = Depends(get_db)):
    document = document_service.get_document(db, actor, document_id)
    text = document.extracted_text or ""
    return {**DocumentOut.model_validate(document).model_dump(),
            "character_count": len(text), "word_count": len(text.split())}


@router.get("/{document_id}/text", response_model=DocumentText)
def read_text(document_id: int = DocumentId, actor: User = Depends(writer),
              db: Session = Depends(get_db)):
    document = document_service.get_document(db, actor, document_id)
    return {"id": document.id, "text": document.extracted_text or ""}


@router.delete("/{document_id}", status_code=204)
def delete(document_id: int = DocumentId, actor: User = Depends(writer),
           db: Session = Depends(get_db)):
    document_service.delete_document(db, actor, document_id)

def processing_info(db: Session, document) -> dict:
    model = db.scalar(select(DocumentChunk.embedding_model)
                      .where(DocumentChunk.document_id == document.id).limit(1))
    return {"id": document.id, "status": document.status, "chunk_count": document.chunk_count,
            "embedding_model": model, "error_message": document.error_message,
            "updated_at": document.updated_at}


@router.post("/{document_id}/process", response_model=ProcessingInfo)
def process(document_id: int = DocumentId, actor: User = Depends(writer),
            db: Session = Depends(get_db)):
    document = document_service.get_document(db, actor, document_id)  # ownership check
    process_document(db, document)
    return processing_info(db, document)


@router.get("/{document_id}/processing", response_model=ProcessingInfo)
def processing(document_id: int = DocumentId, actor: User = Depends(writer),
               db: Session = Depends(get_db)):
    return processing_info(db, document_service.get_document(db, actor, document_id))


@router.get("/{document_id}/chunks", response_model=ChunkList)
def chunks(document_id: int = DocumentId, page: int = Query(1, ge=1, le=10000),
           page_size: int = Query(10, ge=1, le=50), actor: User = Depends(writer),
           db: Session = Depends(get_db)):
    document = document_service.get_document(db, actor, document_id)
    items = db.scalars(select(DocumentChunk).where(DocumentChunk.document_id == document.id)
                       .order_by(DocumentChunk.chunk_index)
                       .offset((page - 1) * page_size).limit(page_size)).all()
    return {"items": items, "total": document.chunk_count, "page": page, "page_size": page_size}
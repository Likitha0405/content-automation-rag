import io
import logging
import zipfile

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.errors import ServiceError
from app.core.permissions import has_permission
from app.models import Document, User
from app.services.extractors import ExtractionError, extract_text
from app.services.storage import storage

logger = logging.getLogger("app.documents")

MIME_TYPES = {
    "pdf": {"application/pdf"},
    "docx": {"application/vnd.openxmlformats-officedocument.wordprocessingml.document"},
    "txt": {"text/plain"},
}


def _clean_name(name: str) -> str:
    name = name.replace("\\", "/").split("/")[-1]  # drop any folder path
    return "".join(c for c in name if c.isprintable()).strip()[-255:]


def _content_matches(data: bytes, file_type: str) -> bool:
    if file_type == "pdf":
        return b"%PDF-" in data[:1024]
    if file_type == "docx":
        try:
            with zipfile.ZipFile(io.BytesIO(data)) as archive:
                return "word/document.xml" in archive.namelist()
        except zipfile.BadZipFile:
            return False
    return not data.startswith((b"MZ", b"\x7fELF"))  # not a program


def validate(filename: str, mime: str | None, data: bytes) -> tuple[str, str]:
    name = _clean_name(filename)
    file_type = name.rsplit(".", 1)[-1].lower() if "." in name else ""
    if file_type not in MIME_TYPES:
        raise ServiceError(415, "Only PDF, DOCX and TXT files are allowed")
    if mime and mime not in MIME_TYPES[file_type] | {"application/octet-stream"}:
        raise ServiceError(415, "The file type does not match its extension")
    limit = get_settings().max_upload_mb
    if len(data) > limit * 1024 * 1024:
        raise ServiceError(413, f"The file is larger than {limit} MB")
    if not data:
        raise ServiceError(400, "The file is empty")
    if not _content_matches(data, file_type):
        raise ServiceError(415, "The file contents do not match its extension")
    return name, file_type


def process(db: Session, document: Document, data: bytes) -> None:
    """Extract the text. This can move to a background job later."""
    try:
        document.extracted_text = extract_text(data, document.file_type)
        document.status, document.error_message = "ready", None
    except ExtractionError as error:
        document.status, document.error_message = "failed", str(error)
    db.commit()


def upload(db: Session, actor: User, filename: str, mime: str | None, data: bytes) -> Document:
    name, file_type = validate(filename, mime, data)
    key = storage.save(data, file_type)
    try:
        document = Document(
            team_id=actor.team_id, uploaded_by=actor.id, filename=name, storage_key=key,
            file_type=file_type, size_bytes=len(data), status="processing",
        )
        db.add(document)
        db.commit()
    except Exception:
        db.rollback()
        storage.delete(key)  # do not leave an orphaned file
        raise
    process(db, document, data)
    db.refresh(document)
    return document


def _visible(actor: User) -> list:
    filters = [Document.team_id == actor.team_id]
    if not has_permission(actor.role, "documents:manage_all"):
        filters.append(Document.uploaded_by == actor.id)
    return filters


def get_document(db: Session, actor: User, document_id: int) -> Document:
    document = db.scalar(select(Document).where(Document.id == document_id, *_visible(actor)))
    if document is None:
        raise ServiceError(404, "Document not found")
    return document


def list_documents(db: Session, actor: User, file_type, status, page: int, size: int):
    filters = _visible(actor)
    if file_type:
        filters.append(Document.file_type == file_type)
    if status:
        filters.append(Document.status == status)
    total = db.scalar(select(func.count(Document.id)).where(*filters))
    query = select(Document).where(*filters).order_by(Document.id.desc())
    items = db.scalars(query.offset((page - 1) * size).limit(size)).all()
    return items, total


def delete_document(db: Session, actor: User, document_id: int) -> None:
    document = get_document(db, actor, document_id)
    key = document.storage_key
    db.delete(document)
    db.commit()
    if key:
        try:
            storage.delete(key)
        except OSError:
            logger.warning("Could not delete the file for document %s", document_id)
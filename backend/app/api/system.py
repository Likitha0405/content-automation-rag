import logging

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.database import get_db
from app.schemas.system import DatabaseHealthResponse, HealthResponse, RootResponse

router = APIRouter(tags=["System"])


@router.get("/", response_model=RootResponse)
def read_root():
    settings = get_settings()
    return RootResponse(
        message=f"Welcome to the {settings.app_name}",
        version=settings.app_version,
        docs_url="/docs",
    )


@router.get("/health", response_model=HealthResponse)
def health_check():
    """Confirms only that the API process is running."""
    return HealthResponse(status="healthy")

@router.get("/health/db", response_model=DatabaseHealthResponse)
def database_health(db: Session = Depends(get_db)):
    try:
        version = db.scalar(text("SELECT extversion FROM pg_extension WHERE extname = 'vector'"))
    except SQLAlchemyError:
        logging.getLogger("app.database").exception("Database check failed")
        raise HTTPException(status_code=503, detail="Database unavailable")
    if version is None:
        raise HTTPException(status_code=503, detail="pgvector is not enabled")
    return DatabaseHealthResponse(status="connected", pgvector_version=version)
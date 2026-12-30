from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.dependencies import require_permission
from app.core.database import get_db
from app.models import User
from app.schemas.content import GenerateRequest, GenerateResponse
from app.services import content_service
from fastapi import Query

from app.schemas.content import DraftCreate, DraftList, DraftOut
from app.services import draft_service

router = APIRouter(prefix="/content", tags=["Content"])
writer = require_permission("content:write")


@router.post("/generate", response_model=GenerateResponse)
def generate(data: GenerateRequest, actor: User = Depends(writer), db: Session = Depends(get_db)):
    return content_service.generate_content(db, actor, data)

@router.post("/drafts", response_model=DraftOut, status_code=201)
def save(data: DraftCreate, actor: User = Depends(writer), db: Session = Depends(get_db)):
    return draft_service.save_draft(db, actor, data)


@router.get("/drafts", response_model=DraftList)
def drafts(page: int = Query(1, ge=1, le=10000), page_size: int = Query(10, ge=1, le=50),
           actor: User = Depends(writer), db: Session = Depends(get_db)):
    return draft_service.list_drafts(db, actor, page, page_size)
from typing import Literal

from fastapi import APIRouter, Depends, Path, Query
from sqlalchemy.orm import Session

from app.api.dependencies import require_permission
from app.core.database import get_db
from app.models import User
from app.schemas.content import (ContentList, ContentOut, ContentType, ContentUpdate, DraftCreate,
                                 DraftList, DraftOut, GenerateRequest, GenerateResponse,
                                 PlatformKey, Rejection)
from app.services import content_service, content_workflow, draft_service

router = APIRouter(prefix="/content", tags=["Content"])
reader = require_permission("content:view_approved")
writer = require_permission("content:write")
approver = require_permission("content:approve")
ContentId = Path(gt=0, le=2147483647)
Status = Literal["draft", "pending_approval", "approved", "rejected", "archived"]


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


@router.get("", response_model=ContentList)
def list_content(platform: PlatformKey | None = None, status: Status | None = None,
                 content_type: ContentType | None = None, search: str = Query("", max_length=100),
                 sort: Literal["created", "updated"] = "updated",
                 page: int = Query(1, ge=1, le=10000), page_size: int = Query(10, ge=1, le=50),
                 actor: User = Depends(reader), db: Session = Depends(get_db)):
    return content_workflow.list_content(db, actor, platform, status, content_type,
                                         search, sort, page, page_size)


@router.get("/{content_id}", response_model=ContentOut)
def read(content_id: int = ContentId, actor: User = Depends(reader), db: Session = Depends(get_db)):
    return content_workflow.to_dict(db, actor, content_workflow.get_item(db, actor, content_id))


@router.put("/{content_id}", response_model=ContentOut)
def edit(data: ContentUpdate, content_id: int = ContentId, actor: User = Depends(writer),
         db: Session = Depends(get_db)):
    return content_workflow.update(db, actor, content_id, data)


@router.delete("/{content_id}", status_code=204)
def remove(content_id: int = ContentId, actor: User = Depends(writer), db: Session = Depends(get_db)):
    content_workflow.delete(db, actor, content_id)


@router.post("/{content_id}/submit", response_model=ContentOut)
def submit(content_id: int = ContentId, actor: User = Depends(writer), db: Session = Depends(get_db)):
    return content_workflow.change_status(db, actor, content_id, "submit")


@router.post("/{content_id}/approve", response_model=ContentOut)
def approve(content_id: int = ContentId, actor: User = Depends(approver), db: Session = Depends(get_db)):
    return content_workflow.change_status(db, actor, content_id, "approve")


@router.post("/{content_id}/reject", response_model=ContentOut)
def reject(data: Rejection, content_id: int = ContentId, actor: User = Depends(approver),
           db: Session = Depends(get_db)):
    return content_workflow.change_status(db, actor, content_id, "reject", data.reason)


@router.post("/{content_id}/archive", response_model=ContentOut)
def archive(content_id: int = ContentId, actor: User = Depends(approver), db: Session = Depends(get_db)):
    return content_workflow.change_status(db, actor, content_id, "archive")
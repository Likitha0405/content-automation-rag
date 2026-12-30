from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.dependencies import require_permission
from app.core.database import get_db
from app.models import User
from app.schemas.ai import ChatRequest, ChatResponse
from app.services import chat_service

router = APIRouter(prefix="/ai", tags=["AI"])


@router.post("/chat", response_model=ChatResponse)
def chat(data: ChatRequest, actor: User = Depends(require_permission("documents:write")),
         db: Session = Depends(get_db)):
    return chat_service.answer_question(db, actor, data.question, data.top_k, data.document_id)
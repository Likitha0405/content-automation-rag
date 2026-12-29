from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.dependencies import require_permission
from app.core.database import get_db
from app.models import User
from app.schemas.search import RagResponse, SearchRequest, SearchResponse
from app.services import retrieval_service
from app.services.context_service import build_context

router = APIRouter(tags=["Retrieval"])
reader = require_permission("documents:write")


def run(db: Session, actor: User, data: SearchRequest):
    return retrieval_service.search(db, actor, data.query, data.top_k, data.document_id)


@router.post("/search/semantic", response_model=SearchResponse)
def semantic_search(data: SearchRequest, actor: User = Depends(reader),
                    db: Session = Depends(get_db)):
    results = run(db, actor, data)
    return {"query": data.query, "count": len(results), "results": results}


@router.post("/rag/retrieve", response_model=RagResponse)
def rag_retrieve(data: SearchRequest, actor: User = Depends(reader),
                 db: Session = Depends(get_db)):
    context, sources = build_context(run(db, actor, data))
    return {
        "query": data.query,
        "status": "found" if sources else "no_relevant_context",
        "message": f"{len(sources)} passages found" if sources
        else "Nothing relevant was found in your documents",
        "context": context,
        "sources": sources,
    }
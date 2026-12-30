from sqlalchemy.orm import Session

from app.models import User
from app.services import gemini_service, retrieval_service
from app.services.context_service import build_context
from app.services.prompts import SYSTEM_INSTRUCTION, build_prompt

NO_CONTEXT = "I could not find anything about this in your documents."


def answer_question(db: Session, actor: User, question: str,
                    top_k: int | None, document_id: int | None) -> dict:
    results = retrieval_service.search(db, actor, question, top_k, document_id)  # Step 9
    context, sources = build_context(results)
    db.close()  # free the database connection while we wait for Gemini

    if not sources:  # nothing relevant, so do not ask the model to guess
        return {"question": question, "answer": NO_CONTEXT, "sources": [], "context_used": False}

    answer = gemini_service.generate(SYSTEM_INSTRUCTION, build_prompt(question, context))
    return {
        "question": question,
        "answer": answer,
        "context_used": True,
        "sources": [
            {"number": s["number"], "document_id": s["document_id"],
             "document_name": s["filename"], "chunk_id": s["chunk_id"],
             "page_number": s["page_number"], "relevance": round(s["distance"], 3)}
            for s in sources
        ],
    }
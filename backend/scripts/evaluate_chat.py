import sys
import time

from sqlalchemy.orm import Session

from app.core.database import engine
from app.core.errors import ServiceError
from app.models import DocumentChunk, User
from app.services import chat_service

QUESTIONS = [
    "What is the brand voice of Nivara Botanics?",
    "What products does the business offer?",
    "What is the illustrative price of the Gentle Face Cleanser?",
    "Who is the target audience?",
    "What are the brand's content pillars?",
    "What type of claims should the brand avoid?",
    "What is the brand's contact email?",
    "What information is not available in the uploaded documents?",
]

for number, question in enumerate(QUESTIONS, start=1):
    print(f"\n===== {number}. {question}")
    with Session(engine) as db:
        user = db.get(User, int(sys.argv[1]))
        try:
            reply = chat_service.answer_question(db, user, question, None, None)
        except ServiceError as error:
            print("ERROR:", error.status_code, error.message)
            continue
        print("ANSWER:", reply["answer"])
        for source in reply["sources"]:
            text = db.get(DocumentChunk, source["chunk_id"]).content
            print(f"  [{source['number']}] {source['document_name']} "
                  f"({source['relevance']}): {text[:80]!r}")
    time.sleep(5)  # stay within the free rate limit
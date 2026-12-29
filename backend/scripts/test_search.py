import sys

from sqlalchemy.orm import Session

from app.core.database import engine
from app.models import Document, User
from app.services import retrieval_service

user_id, query = int(sys.argv[1]), sys.argv[2]

with Session(engine) as db:
    user = db.get(User, user_id)
    results = retrieval_service.search(db, user, query)
    print(f"User {user_id} ({user.role}): {len(results)} results")
    for r in results:
        print(f"\n{r.distance:.3f}  {r.filename}  page {r.page_number}")
        print(r.content[:200].replace("\n", " "))
    safe = all(db.get(Document, r.document_id).team_id == user.team_id for r in results)
    print("\nOnly own workspace:", safe)
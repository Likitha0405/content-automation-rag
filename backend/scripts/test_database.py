from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.database import engine
from app.models import Document, DocumentChunk, Team
from app.repositories import user_repository as users

EMAIL = "database-test@example.com"

with Session(engine) as session:
    try:
        team = Team(name="Test team")
        session.add(team)
        session.flush()

        user = users.create_user(session, team.id, EMAIL, "not-a-real-hash")
        print("Insert: OK")

        assert users.get_by_email(session, EMAIL) is user
        print("Read: OK")

        user.role = "admin"
        session.flush()
        session.refresh(user)
        assert user.role == "admin"
        print("Update: OK")

        vector = [1.0] + [0.0] * 383
        document = Document(team_id=team.id, filename="test.txt", file_type="txt", size_bytes=4)
        document.chunks.append(DocumentChunk(chunk_index=0, content="test", embedding=vector))
        session.add(document)
        session.flush()
        distance = session.scalar(
            select(DocumentChunk.embedding.cosine_distance(vector))
            .where(DocumentChunk.document_id == document.id)
        )
        assert abs(distance) < 0.0001
        print("Vector search: OK")

        users.delete_user(session, user)
        assert users.get_by_email(session, EMAIL) is None
        print("Delete: OK")
    finally:
        session.rollback()
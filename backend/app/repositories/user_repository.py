from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import User


def create_user(session: Session, team_id: int, email: str, password_hash: str) -> User:
    user = User(team_id=team_id, email=email, password_hash=password_hash)
    session.add(user)
    session.flush()  # sends the INSERT; the caller decides whether to commit
    return user


def get_by_email(session: Session, email: str) -> User | None:
    return session.scalar(select(User).where(User.email == email))


def delete_user(session: Session, user: User) -> None:
    session.delete(user)
    session.flush()
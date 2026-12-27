from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core import security
from app.models import Team, User, UserProfile
from app.repositories import user_repository as users


class EmailTaken(Exception):
    pass


def register(db: Session, full_name: str, email: str, password: str) -> User:
    email = email.lower()
    if users.get_by_email(db, email):
        raise EmailTaken
    try:
        team = Team(name=f"{full_name}'s workspace")
        db.add(team)
        db.flush()
        user = users.create_user(db, team.id, email, security.hash_password(password))
        user.role = "admin"
        user.profile = UserProfile(full_name=full_name)
        db.commit()  # team, user and profile are saved together
    except IntegrityError:  # same email registered at the same moment
        db.rollback()
        raise EmailTaken
    return user


def authenticate(db: Session, email: str, password: str) -> User | None:
    user = users.get_by_email(db, email.lower())
    stored_hash = user.password_hash if user else security.DUMMY_HASH
    if not security.verify_password(password, stored_hash):
        return None
    return user if user and user.is_active else None
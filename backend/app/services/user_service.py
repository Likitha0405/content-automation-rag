from sqlalchemy import func, or_, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.errors import ServiceError
from app.core.permissions import has_permission
from app.core.security import hash_password
from app.models import AuditLog, User, UserProfile
from app.repositories import user_repository as users


def _log(db: Session, actor: User, target: User, action: str, **details):
    db.add(AuditLog(team_id=actor.team_id, actor_id=actor.id,
                    target_user_id=target.id, action=action, details=details))


def get_user(db: Session, actor: User, user_id: int) -> User:
    if user_id != actor.id and not has_permission(actor.role, "users:manage"):
        raise ServiceError(403, "You do not have permission to do this")
    user = db.get(User, user_id)
    if user is None or user.team_id != actor.team_id:  # other workspaces stay hidden
        raise ServiceError(404, "User not found")
    return user


def list_users(db: Session, actor: User, search: str, role: str | None, page: int, size: int):
    filters = [User.team_id == actor.team_id]
    if role:
        filters.append(User.role == role)
    if search:
        filters.append(or_(User.email.icontains(search, autoescape=True),
                           UserProfile.full_name.icontains(search, autoescape=True)))
    query = select(User).outerjoin(UserProfile).where(*filters)
    total = db.scalar(select(func.count()).select_from(query.subquery()))
    items = db.scalars(query.order_by(User.id).offset((page - 1) * size).limit(size)).all()
    return items, total


def create_member(db: Session, actor: User, data) -> User:
    email = data.email.lower()
    if users.get_by_email(db, email):
        raise ServiceError(409, "This email is already registered")
    try:
        user = users.create_user(db, actor.team_id, email, hash_password(data.password))
        user.role = data.role
        user.profile = UserProfile(full_name=data.full_name)
        _log(db, actor, user, "user_created", role=data.role)
        db.commit()
    except IntegrityError:
        db.rollback()
        raise ServiceError(409, "This email is already registered")
    return user


def rename(db: Session, actor: User, user_id: int, full_name: str) -> User:
    user = get_user(db, actor, user_id)
    name = full_name.strip()
    if not 2 <= len(name) <= 100:
        raise ServiceError(422, "Name must be 2 to 100 characters")
    if user.profile:
        user.profile.full_name = name
    else:
        user.profile = UserProfile(full_name=name)
    _log(db, actor, user, "user_renamed")
    db.commit()
    return user


def change_access(db: Session, actor: User, user_id: int, **changes) -> User:
    """Change role or status. changes is role=... or is_active=..."""
    if user_id == actor.id:
        raise ServiceError(400, "You cannot change your own role or status")
    # Lock the workspace's users so two admins cannot remove each other at once
    db.scalars(select(User).where(User.team_id == actor.team_id).order_by(User.id)
               .with_for_update().execution_options(populate_existing=True)).all()
    if not actor.is_active or actor.role != "admin":
        raise ServiceError(403, "You no longer have permission to do this")
    user = get_user(db, actor, user_id)
    for field, value in changes.items():
        setattr(user, field, value)
    _log(db, actor, user, "access_changed", **changes)
    db.commit()
    return user
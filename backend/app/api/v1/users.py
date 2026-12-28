from fastapi import APIRouter, Depends, Path, Query
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_user, require_permission
from app.api.v1.auth import to_response
from app.core.database import get_db
from app.models import User
from app.schemas.auth import UserResponse
from app.schemas.user import Role, RoleUpdate, StatusUpdate, UserCreate, UserList, UserUpdate
from app.services import user_service

router = APIRouter(prefix="/users", tags=["Users"])
admin = require_permission("users:manage")
UserId = Path(gt=0, le=2147483647)


@router.get("", response_model=UserList)
def list_users(search: str = Query("", max_length=100), role: Role | None = None,
               page: int = Query(1, ge=1, le=10000), page_size: int = Query(10, ge=1, le=50),
               actor: User = Depends(admin), db: Session = Depends(get_db)):
    items, total = user_service.list_users(db, actor, search, role, page, page_size)
    return UserList(items=[to_response(u) for u in items], total=total,
                    page=page, page_size=page_size)


@router.post("", response_model=UserResponse, status_code=201)
def create_user(data: UserCreate, actor: User = Depends(admin), db: Session = Depends(get_db)):
    return to_response(user_service.create_member(db, actor, data))


@router.get("/{user_id}", response_model=UserResponse)
def read_user(user_id: int = UserId, actor: User = Depends(get_current_user),
              db: Session = Depends(get_db)):
    return to_response(user_service.get_user(db, actor, user_id))


@router.put("/{user_id}", response_model=UserResponse)
def update_user(data: UserUpdate, user_id: int = UserId,
                actor: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return to_response(user_service.rename(db, actor, user_id, data.full_name))


@router.patch("/{user_id}/role", response_model=UserResponse)
def change_role(data: RoleUpdate, user_id: int = UserId,
                actor: User = Depends(admin), db: Session = Depends(get_db)):
    return to_response(user_service.change_access(db, actor, user_id, role=data.role))


@router.patch("/{user_id}/status", response_model=UserResponse)
def change_status(data: StatusUpdate, user_id: int = UserId,
                  actor: User = Depends(admin), db: Session = Depends(get_db)):
    user = user_service.change_access(db, actor, user_id, is_active=data.is_active)
    return to_response(user)


@router.delete("/{user_id}", response_model=UserResponse)
def remove_user(user_id: int = UserId, actor: User = Depends(admin),
                db: Session = Depends(get_db)):
    """Deactivates the account, so its content history is kept."""
    return to_response(user_service.change_access(db, actor, user_id, is_active=False))
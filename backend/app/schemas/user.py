from typing import Literal

from pydantic import BaseModel

from app.schemas.auth import RegisterRequest, UserResponse

Role = Literal["admin", "editor", "viewer"]


class UserCreate(RegisterRequest):
    role: Role = "viewer"


class UserUpdate(BaseModel):
    full_name: str


class RoleUpdate(BaseModel):
    role: Role


class StatusUpdate(BaseModel):
    is_active: bool


class UserList(BaseModel):
    items: list[UserResponse]
    total: int
    page: int
    page_size: int
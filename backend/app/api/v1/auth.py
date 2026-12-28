from fastapi import APIRouter, Depends, HTTPException, Response
from sqlalchemy.orm import Session

from app.api.dependencies import COOKIE_NAME, get_current_user
from app.core.config import get_settings
from app.core.database import get_db
from app.core.security import create_access_token
from app.models import User
from app.schemas.auth import LoginRequest, RegisterRequest, UserResponse
from app.services import auth_service
from app.core.permissions import ROLE_PERMISSIONS

router = APIRouter(prefix="/auth", tags=["Authentication"])


def to_response(user: User) -> UserResponse:
    return UserResponse(
        permissions=sorted(ROLE_PERMISSIONS.get(user.role, set())),
        id=user.id,
        full_name=user.profile.full_name if user.profile else "",
        email=user.email,
        role=user.role,
        created_at=user.created_at,
        is_active=user.is_active
    )


@router.post("/register", response_model=UserResponse, status_code=201)
def register(data: RegisterRequest, db: Session = Depends(get_db)):
    try:
        user = auth_service.register(db, data.full_name, data.email, data.password)
    except auth_service.EmailTaken:
        raise HTTPException(status_code=409, detail="This email is already registered")
    return to_response(user)


@router.post("/login", response_model=UserResponse)
def login(data: LoginRequest, response: Response, db: Session = Depends(get_db)):
    user = auth_service.authenticate(db, data.email, data.password)
    if user is None:
        raise HTTPException(status_code=401, detail="Incorrect email or password")
    settings = get_settings()
    response.set_cookie(
        COOKIE_NAME,
        create_access_token(user.id),
        max_age=settings.access_token_expire_minutes * 60,
        httponly=True,  # JavaScript cannot read it
        secure=settings.cookie_secure,
        samesite="lax",
    )
    return to_response(user)


@router.post("/logout", status_code=204)
def logout(response: Response):
    response.delete_cookie(
        COOKIE_NAME, httponly=True, secure=get_settings().cookie_secure, samesite="lax"
    )


@router.get("/me", response_model=UserResponse)
def me(user: User = Depends(get_current_user)):
    return to_response(user)
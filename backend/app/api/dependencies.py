from fastapi import Depends, HTTPException
from fastapi.security import APIKeyCookie
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import decode_access_token
from app.models import User

COOKIE_NAME = "access_token"
cookie_scheme = APIKeyCookie(name=COOKIE_NAME, auto_error=False)


def get_current_user(
    token: str | None = Depends(cookie_scheme), db: Session = Depends(get_db)
) -> User:
    user_id = decode_access_token(token) if token else None
    user = db.get(User, user_id) if user_id else None
    if user is None or not user.is_active:
        raise HTTPException(status_code=401, detail="Please sign in again")
    return user
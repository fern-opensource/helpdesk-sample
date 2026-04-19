from fastapi import Depends, Header, HTTPException, status

from app.config import settings


def get_token(authorization: str | None = Header(default=None)) -> str | None:
    if not authorization:
        return None
    if authorization.lower().startswith("bearer "):
        return authorization[7:]
    return authorization


def require_admin(token: str | None = Depends(get_token)) -> None:
    if token != settings.admin_token:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "admin token required")

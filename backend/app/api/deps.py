from fastapi import Depends, Header
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional

from app.database import get_db
from app.utils.security import decode_access_token
from app.services.auth_service import get_current_user
from app.models.user import User
from app.utils.exceptions import UnauthorizedException


async def get_current_user_from_token(
    authorization: Optional[str] = Header(None),
    db: AsyncSession = Depends(get_db),
) -> User:
    if not authorization:
        raise UnauthorizedException("Missing authorization header")
    scheme, _, token = authorization.partition(" ")
    if scheme.lower() != "bearer" or not token:
        raise UnauthorizedException("Invalid authorization scheme")

    payload = decode_access_token(token)
    if not payload:
        raise UnauthorizedException("Invalid or expired token")

    user_id = payload.get("sub")
    if not user_id:
        raise UnauthorizedException("Invalid token payload")

    return await get_current_user(db, user_id)


async def get_admin_user(current_user: User = Depends(get_current_user_from_token)) -> User:
    if current_user.role.value != "admin":
        raise UnauthorizedException("Admin access required")
    return current_user

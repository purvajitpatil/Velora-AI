from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import BaseModel

from app.database import get_db
from app.api.deps import get_current_user_from_token
from app.models.user import User
from app.schemas.auth import UserResponse

router = APIRouter()


class UpdateUserRequest(BaseModel):
    name: str


@router.get("/me", response_model=UserResponse)
async def get_current_user_profile(current_user: User = Depends(get_current_user_from_token)):
    return UserResponse.model_validate(current_user)


@router.put("/me", response_model=UserResponse)
async def update_current_user_profile(
    req: UpdateUserRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user_from_token),
):
    current_user.name = req.name
    await db.flush()
    await db.refresh(current_user)
    return UserResponse.model_validate(current_user)

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.schemas.auth import SignupRequest, LoginRequest, AuthResponse, UserResponse
from app.services.auth_service import signup, login, get_current_user
from app.api.deps import get_current_user_from_token
from app.models.user import User

router = APIRouter()


@router.post("/signup", response_model=AuthResponse, status_code=201)
async def register(req: SignupRequest, db: AsyncSession = Depends(get_db)):
    return await signup(db, req)


@router.post("/login", response_model=AuthResponse)
async def login_endpoint(req: LoginRequest, db: AsyncSession = Depends(get_db)):
    return await login(db, req)


@router.get("/me", response_model=UserResponse)
async def get_me(current_user: User = Depends(get_current_user_from_token)):
    return UserResponse.model_validate(current_user)

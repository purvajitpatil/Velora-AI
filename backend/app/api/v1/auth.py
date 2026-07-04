from fastapi import APIRouter, Depends, Request
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.schemas.auth import SignupRequest, LoginRequest, AuthResponse, UserResponse
from app.services.auth_service import signup, login, get_current_user
from app.api.deps import get_current_user_from_token
from app.models.user import User
from app.middleware.rate_limit import limiter

router = APIRouter()


@router.post("/signup", response_model=AuthResponse, status_code=201)
@limiter.limit("5/minute")
async def register(request: Request, req: SignupRequest, db: AsyncSession = Depends(get_db)):
    return await signup(db, req)


@router.post("/login", response_model=AuthResponse)
@limiter.limit("10/minute")
async def login_endpoint(request: Request, req: LoginRequest, db: AsyncSession = Depends(get_db)):
    return await login(db, req)


@router.get("/me", response_model=UserResponse)
async def get_me(current_user: User = Depends(get_current_user_from_token)):
    return UserResponse.model_validate(current_user)

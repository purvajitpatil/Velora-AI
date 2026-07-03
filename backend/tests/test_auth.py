import pytest
import pytest_asyncio
from sqlalchemy.ext.asyncio import AsyncSession

from app.services.auth_service import signup, login
from app.schemas.auth import SignupRequest, LoginRequest
from app.utils.exceptions import ConflictException, UnauthorizedException


@pytest.mark.asyncio
async def test_signup_success(db_session: AsyncSession):
    req = SignupRequest(email="new@example.com", password="password123", name="New User")
    result = await signup(db_session, req)
    assert result.access_token
    assert result.user.email == "new@example.com"
    assert result.user.name == "New User"


@pytest.mark.asyncio
async def test_signup_duplicate_email(db_session: AsyncSession, test_user):
    req = SignupRequest(email="test@example.com", password="password123", name="Test")
    with pytest.raises(ConflictException):
        await signup(db_session, req)


@pytest.mark.asyncio
async def test_login_success(db_session: AsyncSession, test_user):
    req = LoginRequest(email="test@example.com", password="password123")
    result = await login(db_session, req)
    assert result.access_token
    assert result.user.email == "test@example.com"


@pytest.mark.asyncio
async def test_login_wrong_password(db_session: AsyncSession, test_user):
    req = LoginRequest(email="test@example.com", password="wrongpassword")
    with pytest.raises(UnauthorizedException):
        await login(db_session, req)


@pytest.mark.asyncio
async def test_login_nonexistent_user(db_session: AsyncSession):
    req = LoginRequest(email="nobody@example.com", password="password123")
    with pytest.raises(UnauthorizedException):
        await login(db_session, req)

import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from app.services.workspace_service import create_workspace, get_workspaces, get_workspace
from app.schemas.workspace import WorkspaceCreate
from app.utils.exceptions import NotFoundException, ForbiddenException


@pytest.mark.asyncio
async def test_create_workspace(db_session: AsyncSession, test_user):
    req = WorkspaceCreate(name="Test Workspace", description="A test workspace")
    ws = await create_workspace(db_session, req, test_user.id)
    assert ws.name == "Test Workspace"
    assert ws.owner_id == test_user.id


@pytest.mark.asyncio
async def test_get_workspaces(db_session: AsyncSession, test_user):
    req = WorkspaceCreate(name="WS1")
    await create_workspace(db_session, req, test_user.id)
    req2 = WorkspaceCreate(name="WS2")
    await create_workspace(db_session, req2, test_user.id)

    workspaces = await get_workspaces(db_session, test_user.id)
    assert len(workspaces) >= 2


@pytest.mark.asyncio
async def test_get_workspace_not_found(db_session: AsyncSession, test_user):
    with pytest.raises(NotFoundException):
        await get_workspace(db_session, "nonexistent-id", test_user.id)


@pytest.mark.asyncio
async def test_get_workspace_no_access(db_session: AsyncSession, test_user):
    from app.models.user import User, UserRole
    from app.utils.security import hash_password

    other_user = User(
        email="other@example.com",
        password_hash=hash_password("password123"),
        name="Other",
        role=UserRole.USER,
    )
    db_session.add(other_user)
    await db_session.flush()

    req = WorkspaceCreate(name="Private")
    ws = await create_workspace(db_session, req, test_user.id)
    with pytest.raises(ForbiddenException):
        await get_workspace(db_session, ws.id, other_user.id)

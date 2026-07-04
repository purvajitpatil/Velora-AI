from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, or_

from app.models.workspace import Workspace, WorkspaceMember, MemberRole
from app.models.user import User
from app.schemas.workspace import WorkspaceCreate, WorkspaceUpdate, WorkspaceResponse, WorkspaceMemberResponse, AddMemberRequest
from app.utils.exceptions import NotFoundException, ForbiddenException, ConflictException


async def create_workspace(db: AsyncSession, req: WorkspaceCreate, user_id: str) -> Workspace:
    workspace = Workspace(name=req.name, description=req.description, owner_id=user_id)
    db.add(workspace)
    await db.flush()

    member = WorkspaceMember(workspace_id=workspace.id, user_id=user_id, role=MemberRole.ADMIN)
    db.add(member)
    await db.flush()
    await db.refresh(workspace)
    return workspace


async def get_workspaces(db: AsyncSession, user_id: str) -> list[WorkspaceResponse]:
    subq = select(WorkspaceMember.workspace_id).where(WorkspaceMember.user_id == user_id).scalar_subquery()
    q = select(Workspace).where(Workspace.id.in_(subq)).order_by(Workspace.created_at.desc())
    result = await db.execute(q)
    workspaces = result.scalars().all()

    responses = []
    for ws in workspaces:
        count_q = select(func.count()).select_from(WorkspaceMember).where(WorkspaceMember.workspace_id == ws.id)
        count_result = await db.execute(count_q)
        member_count = count_result.scalar()
        resp = WorkspaceResponse.model_validate(ws)
        resp.member_count = member_count
        responses.append(resp)
    return responses


async def get_workspace(db: AsyncSession, workspace_id: str, user_id: str) -> Workspace:
    ws = await _get_workspace_for_user(db, workspace_id, user_id)

    count_q = select(func.count()).select_from(WorkspaceMember).where(WorkspaceMember.workspace_id == ws.id)
    count_result = await db.execute(count_q)
    member_count = count_result.scalar()

    result = WorkspaceResponse.model_validate(ws)
    result.member_count = member_count
    return result


async def update_workspace(db: AsyncSession, workspace_id: str, req: WorkspaceUpdate, user_id: str) -> Workspace:
    ws = await _get_workspace_for_user(db, workspace_id, user_id)
    await _check_admin(db, workspace_id, user_id)

    if req.name is not None:
        ws.name = req.name
    if req.description is not None:
        ws.description = req.description
    await db.flush()
    await db.refresh(ws)
    return ws


async def delete_workspace(db: AsyncSession, workspace_id: str, user_id: str):
    ws = await _get_workspace_for_user(db, workspace_id, user_id)
    await _check_admin(db, workspace_id, user_id)
    await db.delete(ws)


async def get_members(db: AsyncSession, workspace_id: str, user_id: str) -> list[WorkspaceMemberResponse]:
    await _get_workspace_for_user(db, workspace_id, user_id)
    q = (
        select(WorkspaceMember, User)
        .join(User, WorkspaceMember.user_id == User.id)
        .where(WorkspaceMember.workspace_id == workspace_id)
    )
    result = await db.execute(q)
    rows = result.all()
    return [
        WorkspaceMemberResponse(
            id=row.WorkspaceMember.id,
            user_id=row.User.id,
            name=row.User.name,
            email=row.User.email,
            role=row.WorkspaceMember.role.value,
            created_at=row.WorkspaceMember.created_at,
        )
        for row in rows
    ]


async def add_member(db: AsyncSession, workspace_id: str, req: AddMemberRequest, user_id: str):
    await _get_workspace_for_user(db, workspace_id, user_id)
    await _check_admin(db, workspace_id, user_id)

    existing = await db.execute(
        select(WorkspaceMember).where(
            WorkspaceMember.workspace_id == workspace_id,
            WorkspaceMember.user_id == req.user_id,
        )
    )
    if existing.scalar_one_or_none():
        raise ConflictException("User is already a member")

    member = WorkspaceMember(workspace_id=workspace_id, user_id=req.user_id, role=MemberRole(req.role))
    db.add(member)
    await db.flush()


async def remove_member(db: AsyncSession, workspace_id: str, member_id: str, user_id: str):
    await _get_workspace_for_user(db, workspace_id, user_id)
    await _check_admin(db, workspace_id, user_id)
    q = select(WorkspaceMember).where(WorkspaceMember.id == member_id, WorkspaceMember.workspace_id == workspace_id)
    result = await db.execute(q)
    member = result.scalar_one_or_none()
    if not member:
        raise NotFoundException("Member", member_id)
    await db.delete(member)


async def _get_workspace_for_user(db: AsyncSession, workspace_id: str, user_id: str) -> Workspace:
    q = select(Workspace).where(Workspace.id == workspace_id)
    result = await db.execute(q)
    ws = result.scalar_one_or_none()
    if not ws:
        raise NotFoundException("Workspace", workspace_id)

    membership = await db.execute(
        select(WorkspaceMember).where(
            WorkspaceMember.workspace_id == workspace_id,
            WorkspaceMember.user_id == user_id,
        )
    )
    if not membership.scalar_one_or_none():
        raise ForbiddenException("You are not a member of this workspace")
    return ws


async def _check_admin(db: AsyncSession, workspace_id: str, user_id: str):
    membership = await db.execute(
        select(WorkspaceMember).where(
            WorkspaceMember.workspace_id == workspace_id,
            WorkspaceMember.user_id == user_id,
            WorkspaceMember.role == MemberRole.ADMIN,
        )
    )
    if not membership.scalar_one_or_none():
        raise ForbiddenException("Admin access required")

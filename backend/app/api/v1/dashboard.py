from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func

from app.database import get_db
from app.api.deps import get_current_user_from_token
from app.models.user import User
from app.models.document import Document, DocumentProcessingResult
from app.models.workspace import WorkspaceMember

router = APIRouter()


@router.get("/{workspace_id}/dashboard")
async def get_dashboard(
    workspace_id: str,
    current_user: User = Depends(get_current_user_from_token),
    db: AsyncSession = Depends(get_db),
):
    membership = await db.execute(
        select(WorkspaceMember).where(
            WorkspaceMember.workspace_id == workspace_id,
            WorkspaceMember.user_id == current_user.id,
        )
    )
    if not membership.scalar_one_or_none():
        from app.utils.exceptions import ForbiddenException
        raise ForbiddenException()

    total_docs = await db.execute(
        select(func.count()).select_from(Document).where(Document.workspace_id == workspace_id)
    )
    by_status_q = select(Document.status, func.count()).where(
        Document.workspace_id == workspace_id
    ).group_by(Document.status)
    by_status = {row.status.value: row[1] for row in (await db.execute(by_status_q)).all()}

    recent_q = select(Document).where(Document.workspace_id == workspace_id).order_by(Document.created_at.desc()).limit(5)
    recent = (await db.execute(recent_q)).scalars().all()

    return {
        "total_documents": total_docs.scalar() or 0,
        "by_status": by_status,
        "recent_documents": [
            {
                "id": d.id,
                "filename": d.filename,
                "status": d.status.value,
                "created_at": d.created_at.isoformat(),
            }
            for d in recent
        ],
    }

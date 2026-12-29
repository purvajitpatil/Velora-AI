from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.api.deps import get_current_user_from_token
from app.models.user import User
from app.services.audit_service import get_audit_logs
from app.services.document_service import check_workspace_access

router = APIRouter()


@router.get("/{workspace_id}/audit-logs")
async def list_audit_logs(
    workspace_id: str,
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
    current_user: User = Depends(get_current_user_from_token),
    db: AsyncSession = Depends(get_db),
):
    await check_workspace_access(db, workspace_id, current_user.id)
    logs, total = await get_audit_logs(db, workspace_id, limit, offset)
    return {
        "logs": [
            {
                "id": log.id,
                "action": log.action,
                "resource_type": log.resource_type,
                "resource_id": log.resource_id,
                "user_id": log.user_id,
                "details": log.details,
                "created_at": log.created_at.isoformat(),
            }
            for log in logs
        ],
        "total": total,
        "limit": limit,
        "offset": offset,
    }

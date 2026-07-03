from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.api.deps import get_current_user_from_token
from app.models.user import User
from app.services.report_service import generate_workspace_report

router = APIRouter()


@router.post("/{workspace_id}/reports/generate")
async def generate_report(
    workspace_id: str,
    start_date: str = Query(None),
    end_date: str = Query(None),
    current_user: User = Depends(get_current_user_from_token),
    db: AsyncSession = Depends(get_db),
):
    report = await generate_workspace_report(db, workspace_id, current_user.id, start_date, end_date)
    return {"report": report}

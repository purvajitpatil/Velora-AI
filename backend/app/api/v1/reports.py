from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import date
from pydantic import BaseModel
from typing import Optional

from app.database import get_db
from app.api.deps import get_current_user_from_token
from app.models.user import User
from app.services.report_service import generate_workspace_report

router = APIRouter()


class ReportGenerateRequest(BaseModel):
    start_date: Optional[date] = None
    end_date: Optional[date] = None


@router.post("/{workspace_id}/reports/generate")
async def generate_report(
    workspace_id: str,
    req: ReportGenerateRequest,
    current_user: User = Depends(get_current_user_from_token),
    db: AsyncSession = Depends(get_db),
):
    report = await generate_workspace_report(db, workspace_id, current_user.id, req.start_date, req.end_date)
    return {"report": report}

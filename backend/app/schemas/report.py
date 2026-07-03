from pydantic import BaseModel
from typing import Optional, Any
from datetime import datetime


class ReportGenerateRequest(BaseModel):
    start_date: Optional[str] = None
    end_date: Optional[str] = None
    include_charts: bool = False


class ReportResponse(BaseModel):
    id: str
    workspace_id: str
    title: str
    report_type: str
    data: Any
    generated_by: str
    created_at: datetime

    model_config = {"from_attributes": True}

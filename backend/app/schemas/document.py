from pydantic import BaseModel, Field
from typing import Optional, Any
from datetime import datetime


class DocumentResponse(BaseModel):
    id: str
    workspace_id: str
    filename: str
    content_type: Optional[str]
    size: Optional[int]
    status: str
    uploaded_by: str
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class DocumentProcessingResultResponse(BaseModel):
    id: str
    document_id: str
    extracted_data: Optional[Any]
    classification: Optional[str]
    priority: Optional[str]
    summary: Optional[str]
    suggested_action: Optional[str]
    confidence: Optional[float]
    processing_time_ms: Optional[int]
    status: str
    error_message: Optional[str]
    additional_metadata: Optional[Any]
    created_at: datetime

    model_config = {"from_attributes": True}


class DocumentDetailResponse(DocumentResponse):
    processing_result: Optional[DocumentProcessingResultResponse] = None

    model_config = {"from_attributes": True}

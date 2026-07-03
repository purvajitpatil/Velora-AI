from fastapi import APIRouter, Depends, UploadFile, File, Form, Query
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional
import os
import uuid

from app.database import get_db
from app.api.deps import get_current_user_from_token
from app.models.user import User
from app.schemas.document import DocumentResponse, DocumentDetailResponse
from app.services import document_service
from app.utils.exceptions import ValidationException

router = APIRouter()


@router.get("/{workspace_id}/documents", response_model=List[DocumentResponse])
async def list_documents(
    workspace_id: str,
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    status: Optional[str] = None,
    search: Optional[str] = None,
    current_user: User = Depends(get_current_user_from_token),
    db: AsyncSession = Depends(get_db),
):
    docs, _ = await document_service.get_documents(
        db, workspace_id, current_user.id, limit, offset, status, search
    )
    return [DocumentResponse.model_validate(d) for d in docs]


@router.post("/{workspace_id}/documents", response_model=DocumentResponse, status_code=201)
async def upload_document(
    workspace_id: str,
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user_from_token),
    db: AsyncSession = Depends(get_db),
):
    if not file.filename:
        raise ValidationException("Filename is required")

    ext = os.path.splitext(file.filename)[1].lower()
    allowed = {".pdf", ".png", ".jpg", ".jpeg", ".docx", ".txt", ".csv", ".xlsx"}
    if ext not in allowed:
        raise ValidationException(f"File type {ext} not allowed")

    content = await file.read()
    storage_dir = f"uploads/{workspace_id}"
    os.makedirs(storage_dir, exist_ok=True)
    storage_filename = f"{uuid.uuid4()}{ext}"
    storage_path = os.path.join(storage_dir, storage_filename)
    with open(storage_path, "wb") as f:
        f.write(content)

    doc = await document_service.upload_document(
        db,
        workspace_id,
        file.filename,
        file.content_type or "application/octet-stream",
        len(content),
        storage_path,
        current_user.id,
    )
    return DocumentResponse.model_validate(doc)


@router.get("/{workspace_id}/documents/{document_id}", response_model=DocumentDetailResponse)
async def get_document(
    workspace_id: str,
    document_id: str,
    current_user: User = Depends(get_current_user_from_token),
    db: AsyncSession = Depends(get_db),
):
    doc = await document_service.get_document(db, document_id, current_user.id)
    return DocumentDetailResponse.model_validate(doc)


@router.delete("/{workspace_id}/documents/{document_id}", status_code=204)
async def delete_document(
    workspace_id: str,
    document_id: str,
    current_user: User = Depends(get_current_user_from_token),
    db: AsyncSession = Depends(get_db),
):
    await document_service.delete_document(db, document_id, current_user.id)

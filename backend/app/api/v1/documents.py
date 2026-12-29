from fastapi import APIRouter, Depends, UploadFile, File, BackgroundTasks, HTTPException, Query, Request
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional
import os
import uuid

from app.database import get_db
from app.api.deps import get_current_user_from_token
from app.models.user import User
from app.models.document import Document
from app.schemas.document import DocumentResponse, DocumentDetailResponse
from app.services import document_service
from app.services.text_extraction import extract_text
from app.utils.exceptions import ValidationException, NotFoundException
from app.ai.langgraph_workflow import run_document_pipeline
from app.middleware.rate_limit import limiter

router = APIRouter()

MAX_UPLOAD_BYTES = 10 * 1024**2


@router.get("/{workspace_id}/documents")
async def list_documents(
    workspace_id: str,
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    status: Optional[str] = None,
    search: Optional[str] = None,
    current_user: User = Depends(get_current_user_from_token),
    db: AsyncSession = Depends(get_db),
):
    docs, total = await document_service.get_documents(
        db, workspace_id, current_user.id, limit, offset, status, search
    )
    return {
        "items": [DocumentResponse.model_validate(d) for d in docs],
        "total": total,
        "limit": limit,
        "offset": offset,
    }


async def _process_document_background(
    _,
    document_id: str,
    storage_path: str,
    user_id: str,
):
    from app.database import AsyncSessionLocal
    async with AsyncSessionLocal() as session:
        result = await session.execute(select(Document).where(Document.id == document_id))
        doc = result.scalar_one_or_none()
        if not doc:
            return

        try:
            with open(storage_path, "rb") as f:
                content_bytes = f.read()
            document_content = extract_text(content_bytes, doc.filename)
        except Exception:
            document_content = f"[Binary file: {doc.filename}]"

        await run_document_pipeline(session, doc, document_content, user_id)
        await session.commit()


@router.post("/{workspace_id}/documents", response_model=DocumentResponse, status_code=201)
@limiter.limit("10/minute")
async def upload_document(
    request: Request,
    workspace_id: str,
    file: UploadFile = File(...),
    background_tasks: BackgroundTasks = BackgroundTasks(),
    current_user: User = Depends(get_current_user_from_token),
    db: AsyncSession = Depends(get_db),
):
    if not file.filename:
        raise ValidationException("Filename is required")

    ext = os.path.splitext(file.filename)[1].lower()
    allowed = {".pdf", ".png", ".jpg", ".jpeg", ".docx", ".txt", ".csv", ".xlsx"}
    if ext not in allowed:
        raise ValidationException(f"File type {ext} not allowed")

    # Check before anything is written to the disk
    await document_service.check_workspace_access(db, workspace_id, current_user.id)
    content = await file.read(MAX_UPLOAD_BYTES + 1)
    if len(content) > MAX_UPLOAD_BYTES:
        raise HTTPException(status_code=413, detail=f"Files can be at most {MAX_UPLOAD_BYTES // 1024**2} MB")
    if not content:
        raise ValidationException("The file is empty")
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

    background_tasks.add_task(
        _process_document_background,
        None,
        doc.id,
        storage_path,
        current_user.id,
    )

    return DocumentResponse.model_validate(doc)


@router.post("/{workspace_id}/documents/{document_id}/process", status_code=202)
@limiter.limit("10/minute")
async def process_document(
    request: Request,
    workspace_id: str,
    document_id: str,
    background_tasks: BackgroundTasks = BackgroundTasks(),
    current_user: User = Depends(get_current_user_from_token),
    db: AsyncSession = Depends(get_db),
):
    doc = await document_service.get_document(db, document_id, current_user.id)
    if doc.status == "processing":
        raise ValidationException("Document is already being processed")

    background_tasks.add_task(
        _process_document_background,
        None,
        doc.id,
        doc.storage_path,
        current_user.id,
    )
    return {"message": "Processing started", "document_id": document_id}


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

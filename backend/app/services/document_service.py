from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from pathlib import Path
from typing import Optional

from app.models.document import Document, DocumentProcessingResult, DocumentStatus
from app.models.workspace import WorkspaceMember, MemberRole
from app.utils.exceptions import NotFoundException, ForbiddenException


async def upload_document(
    db: AsyncSession,
    workspace_id: str,
    filename: str,
    content_type: str,
    size: int,
    storage_path: str,
    user_id: str,
) -> Document:
    await check_workspace_access(db, workspace_id, user_id)
    doc = Document(
        workspace_id=workspace_id,
        filename=filename,
        content_type=content_type,
        size=size,
        storage_path=storage_path,
        status=DocumentStatus.PENDING,
        uploaded_by=user_id,
    )
    db.add(doc)
    await db.flush()
    await db.refresh(doc)
    return doc


async def get_documents(
    db: AsyncSession,
    workspace_id: str,
    user_id: str,
    limit: int = 20,
    offset: int = 0,
    status: Optional[str] = None,
    search: Optional[str] = None,
) -> tuple[list[Document], int]:
    await check_workspace_access(db, workspace_id, user_id)

    query = select(Document).where(Document.workspace_id == workspace_id)
    count_query = select(func.count()).select_from(Document).where(Document.workspace_id == workspace_id)

    if status:
        query = query.where(Document.status == status)
        count_query = count_query.where(Document.status == status)

    if search:
        search_filter = Document.filename.ilike(f"%{search}%")
        query = query.where(search_filter)
        count_query = count_query.where(search_filter)

    total_result = await db.execute(count_query)
    total = total_result.scalar()

    query = query.order_by(Document.created_at.desc()).offset(offset).limit(limit)
    result = await db.execute(query)
    docs = result.scalars().all()
    return list(docs), total


async def get_document(db: AsyncSession, document_id: str, user_id: str) -> Document:
    result = await db.execute(select(Document).where(Document.id == document_id))
    doc = result.scalar_one_or_none()
    if not doc:
        raise NotFoundException("Document", document_id)
    await check_workspace_access(db, doc.workspace_id, user_id)

    q2 = select(DocumentProcessingResult).where(DocumentProcessingResult.document_id == document_id)
    r2 = await db.execute(q2)
    doc.processing_result = r2.scalar_one_or_none()
    return doc


async def delete_document(db: AsyncSession, document_id: str, user_id: str):
    result = await db.execute(select(Document).where(Document.id == document_id))
    doc = result.scalar_one_or_none()
    if not doc:
        raise NotFoundException("Document", document_id)
    await check_workspace_access(db, doc.workspace_id, user_id)
    await db.delete(doc)
    if doc.storage_path:
        Path(doc.storage_path).unlink(missing_ok=True)


async def check_workspace_access(db: AsyncSession, workspace_id: str, user_id: str):
    q = select(WorkspaceMember).where(
        WorkspaceMember.workspace_id == workspace_id,
        WorkspaceMember.user_id == user_id,
    )
    result = await db.execute(q)
    if not result.scalar_one_or_none():
        raise ForbiddenException("Access denied to this workspace")

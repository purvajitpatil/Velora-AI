from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, or_
from typing import List

from app.database import get_db
from app.api.deps import get_current_user_from_token
from app.models.user import User
from app.models.document import Document, DocumentProcessingResult
from app.models.workspace import WorkspaceMember
from app.utils.exceptions import ForbiddenException

router = APIRouter()


@router.get("/{workspace_id}/search")
async def search_documents(
    workspace_id: str,
    q: str = Query(..., min_length=1, max_length=200),
    limit: int = Query(20, ge=1, le=100),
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
        raise ForbiddenException("Access denied to this workspace")

    docs_q = (
        select(Document)
        .where(Document.workspace_id == workspace_id)
        .where(
            or_(
                Document.filename.ilike(f"%{q}%"),
            )
        )
        .order_by(Document.created_at.desc())
        .limit(limit)
    )
    docs = (await db.execute(docs_q)).scalars().all()

    results = []
    for doc in docs:
        r_q = select(DocumentProcessingResult).where(DocumentProcessingResult.document_id == doc.id)
        result = (await db.execute(r_q)).scalar_one_or_none()
        results.append({
            "id": doc.id,
            "filename": doc.filename,
            "status": doc.status.value,
            "classification": result.classification if result else None,
            "summary": result.summary if result else None,
            "created_at": doc.created_at.isoformat(),
        })
    return {"results": results, "query": q}

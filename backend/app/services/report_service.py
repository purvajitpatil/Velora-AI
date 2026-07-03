import uuid
from datetime import datetime, timezone
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func

from app.models.document import Document, DocumentProcessingResult, DocumentStatus
from app.models.audit import AuditLog


async def generate_workspace_report(
    db: AsyncSession,
    workspace_id: str,
    user_id: str,
    start_date: str = None,
    end_date: str = None,
) -> dict:
    base_q = select(Document).where(Document.workspace_id == workspace_id)
    if start_date:
        base_q = base_q.where(Document.created_at >= start_date)
    if end_date:
        base_q = base_q.where(Document.created_at <= end_date)

    docs_result = await db.execute(base_q)
    docs = docs_result.scalars().all()

    total = len(docs)
    by_status = {"pending": 0, "processing": 0, "completed": 0, "failed": 0}
    by_type = {}
    by_priority = {}

    for doc in docs:
        if doc.status.value in by_status:
            by_status[doc.status.value] += 1

    results_q = select(DocumentProcessingResult).where(
        DocumentProcessingResult.document_id.in_([d.id for d in docs])
    )
    results_r = await db.execute(results_q)
    results = results_r.scalars().all()

    for r in results:
        if r.classification:
            by_type[r.classification] = by_type.get(r.classification, 0) + 1
        if r.priority:
            by_priority[r.priority] = by_priority.get(r.priority, 0) + 1

    return {
        "total_documents": total,
        "by_status": by_status,
        "by_type": by_type,
        "by_priority": by_priority,
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "workspace_id": workspace_id,
    }

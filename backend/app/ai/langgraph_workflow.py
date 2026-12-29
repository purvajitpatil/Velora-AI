import logging
import operator
import time
from functools import lru_cache
from typing import Annotated, TypedDict

from langgraph.graph import END, START, StateGraph
from sqlalchemy import delete

from app.ai.nodes import (
    extract_node,
    classify_node,
    prioritize_node,
    summarize_node,
    action_node,
)
from app.services.audit_service import create_audit_log
from app.models.document import Document, DocumentProcessingResult, DocumentStatus
from app.models.audit import AuditLog

logger = logging.getLogger(__name__)


class WorkflowState(TypedDict):
    document_id: str
    document_content: str
    extracted_data: dict
    classification: str
    priority: str
    summary: str
    suggested_action: str
    errors: Annotated[list, operator.add]  # every step can add to it


@lru_cache
def build_workflow():
    """extract -> classify -> summarize -> prioritize -> suggest an action.

    Priority comes after the summary because its prompt uses it.
    """
    graph = StateGraph(WorkflowState)
    steps = [
        ("extract", extract_node),
        ("classify", classify_node),
        ("summarize", summarize_node),
        ("prioritize", prioritize_node),
        ("suggest_action", action_node),
    ]
    previous = START
    for name, node in steps:
        graph.add_node(name, node)
        graph.add_edge(previous, name)
        previous = name
    graph.add_edge(previous, END)
    return graph.compile()


async def run_document_pipeline(
    db_session,
    document: Document,
    document_content: str,
    user_id: str,
) -> DocumentProcessingResult:
    start_time = time.time()

    # a document keeps one result, so a second run replaces the first
    await db_session.execute(
        delete(DocumentProcessingResult).where(DocumentProcessingResult.document_id == document.id)
    )
    document.status = DocumentStatus.PROCESSING
    # The model takes a while. Commit now so that readers see the status and no lock is held meanwhile.
    await db_session.commit()

    state: WorkflowState = {
        "document_id": document.id,
        "document_content": document_content,
        "extracted_data": {},
        "classification": "",
        "priority": "",
        "summary": "",
        "suggested_action": "",
        "errors": [],
    }

    try:
        state = await build_workflow().ainvoke(state)

        processing_time = int((time.time() - start_time) * 1000)

        result = DocumentProcessingResult(
            document_id=document.id,
            extracted_data=state.get("extracted_data"),
            classification=state.get("classification"),
            priority=state.get("priority"),
            summary=state.get("summary"),
            suggested_action=state.get("suggested_action"),
            processing_time_ms=processing_time,
            status="completed",
            additional_metadata={"node_count": 5, "errors": state.get("errors", [])},
        )
        db_session.add(result)
        document.status = DocumentStatus.COMPLETED
        await db_session.flush()

        await create_audit_log(
            db=db_session,
            action="document_processed",
            resource_type="document",
            resource_id=document.id,
            workspace_id=document.workspace_id,
            user_id=user_id,
            details={
                "classification": state.get("classification"),
                "priority": state.get("priority"),
                "processing_time_ms": processing_time,
            },
        )

        return result

    except Exception as e:
        logger.error(f"Pipeline failed for document {document.id}: {e}")
        processing_time = int((time.time() - start_time) * 1000)

        result = DocumentProcessingResult(
            document_id=document.id,
            status="failed",
            error_message=str(e),
            processing_time_ms=processing_time,
            additional_metadata={"node_count": 5, "errors": [str(e)]},
        )
        db_session.add(result)
        document.status = DocumentStatus.FAILED
        await db_session.flush()

        await create_audit_log(
            db=db_session,
            action="document_processing_failed",
            resource_type="document",
            resource_id=document.id,
            workspace_id=document.workspace_id,
            user_id=user_id,
            details={"error": str(e)},
        )

        return result

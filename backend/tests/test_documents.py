import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from app.services.document_service import upload_document, get_documents, get_document
from app.services.workspace_service import create_workspace
from app.schemas.workspace import WorkspaceCreate
from app.utils.exceptions import NotFoundException


@pytest.mark.asyncio
async def test_upload_document(db_session: AsyncSession, test_user):
    req = WorkspaceCreate(name="Doc Test WS")
    ws = await create_workspace(db_session, req, test_user.id)

    doc = await upload_document(
        db_session,
        ws.id,
        "test_invoice.pdf",
        "application/pdf",
        1024,
        "/tmp/test.pdf",
        test_user.id,
    )
    assert doc.filename == "test_invoice.pdf"
    assert doc.status.value == "pending"
    assert doc.workspace_id == ws.id


@pytest.mark.asyncio
async def test_get_documents(db_session: AsyncSession, test_user):
    req = WorkspaceCreate(name="List Test WS")
    ws = await create_workspace(db_session, req, test_user.id)

    await upload_document(db_session, ws.id, "doc1.pdf", "application/pdf", 100, "/tmp/1.pdf", test_user.id)
    await upload_document(db_session, ws.id, "doc2.pdf", "application/pdf", 200, "/tmp/2.pdf", test_user.id)

    docs, total = await get_documents(db_session, ws.id, test_user.id)
    assert total == 2
    assert len(docs) == 2


@pytest.mark.asyncio
async def test_get_document_not_found(db_session: AsyncSession, test_user):
    req = WorkspaceCreate(name="NotFound WS")
    ws = await create_workspace(db_session, req, test_user.id)

    with pytest.raises(NotFoundException):
        await get_document(db_session, "nonexistent-doc-id", test_user.id)

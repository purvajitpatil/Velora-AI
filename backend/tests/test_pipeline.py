"""The path a user takes: sign up, upload a file, read the result. The language model is a stand-in."""
import io

import pytest_asyncio
from docx import Document as DocxDocument
from httpx import ASGITransport, AsyncClient
from langchain_core.messages import AIMessage
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

import app.database as database
from app.ai import nodes
from app.ai.langgraph_workflow import build_workflow
from app.database import Base
from app.main import app
from app.services.text_extraction import extract_text


class FakeLLM:
    def __init__(self):
        self.prompts = []

    async def ainvoke(self, messages):
        prompt = messages[0].content
        self.prompts.append(prompt)
        if prompt.startswith("You are an AI document analyst"):
            return AIMessage('{"vendor_name": "Acme", "total_amount": 120}')
        if prompt.startswith("Classify"):
            return AIMessage("Invoice")
        if prompt.startswith("Write a concise"):
            return AIMessage("Acme bills 120.")
        if prompt.startswith("Based on the document content"):
            return AIMessage("high")
        return AIMessage("Forward to accounting.")


@pytest_asyncio.fixture
async def llm(monkeypatch):
    fake = FakeLLM()
    monkeypatch.setattr(nodes, "get_llm", lambda: fake)
    return fake


@pytest_asyncio.fixture
async def client(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)  # uploads are written below the working directory
    engine = create_async_engine(f"sqlite+aiosqlite:///{tmp_path}/api.db")
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    monkeypatch.setattr(
        database, "AsyncSessionLocal", async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    )
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test", follow_redirects=True) as c:
        yield c
    await engine.dispose()


def test_graph_runs_the_five_steps():
    assert set(build_workflow().get_graph().nodes) >= {
        "extract", "classify", "summarize", "prioritize", "suggest_action",
    }


def test_text_of_docx_and_unreadable_files():
    buffer = io.BytesIO()
    doc = DocxDocument()
    doc.add_paragraph("Invoice from Acme")
    doc.save(buffer)
    assert extract_text(buffer.getvalue(), "a.docx") == "Invoice from Acme"
    assert "No readable text" in extract_text(b"\x89PNG", "scan.png")


async def test_upload_is_processed_and_can_be_run_again(client, llm):
    body = {"email": "a@example.com", "password": "password123", "name": "Asha"}
    token = (await client.post("/api/v1/auth/signup", json=body)).json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    ws = (await client.post("/api/v1/workspaces", json={"name": "Ops"}, headers=headers)).json()["id"]

    up = await client.post(
        f"/api/v1/workspaces/{ws}/documents",
        files={"file": ("invoice.txt", b"Acme invoice, total 120", "text/plain")},
        headers=headers,
    )
    assert up.status_code == 201
    url = f"/api/v1/workspaces/{ws}/documents/{up.json()['id']}"
    doc = (await client.get(url, headers=headers)).json()
    result = doc["processing_result"]
    assert doc["status"] == "completed"
    assert (result["classification"], result["priority"]) == ("invoice", "high")
    assert result["extracted_data"]["vendor_name"] == "Acme"
    assert result["suggested_action"] == "Forward to accounting."
    assert "Acme bills 120." in llm.prompts[3]  # the priority prompt is given the summary

    assert (await client.post(url + "/process", headers=headers)).status_code == 202
    assert (await client.get(url, headers=headers)).json()["status"] == "completed"

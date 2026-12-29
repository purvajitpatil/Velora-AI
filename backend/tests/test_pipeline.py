"""The path a user takes: sign up, upload a file, read the result. The language model is a stand-in."""
import io

from docx import Document as DocxDocument

from app.ai.langgraph_workflow import build_workflow
from app.services.text_extraction import extract_text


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

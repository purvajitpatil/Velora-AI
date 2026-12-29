import io
import os


def extract_text(content: bytes, filename: str) -> str:
    """Text of an uploaded file. Images and spreadsheets have no reader yet."""
    ext = os.path.splitext(filename)[1].lower()
    if ext == ".pdf":
        from pypdf import PdfReader

        text = "\n".join(page.extract_text() or "" for page in PdfReader(io.BytesIO(content)).pages)
    elif ext == ".docx":
        from docx import Document as DocxDocument

        doc = DocxDocument(io.BytesIO(content))
        lines = [p.text for p in doc.paragraphs]
        lines += [" | ".join(c.text for c in row.cells) for table in doc.tables for row in table.rows]
        text = "\n".join(lines)
    elif ext in {".txt", ".csv"}:
        text = content.decode("utf-8", errors="replace")
    else:
        text = ""
    return text.strip() or f"[No readable text in {filename}]"

# Velora AI

[![CI](https://github.com/purvajitpatil/Velora-AI/actions/workflows/ci.yml/badge.svg)](https://github.com/purvajitpatil/Velora-AI/actions/workflows/ci.yml)

**Upload a business document and get its type, key fields, priority, summary and a suggested next step.** For teams that sort invoices, support tickets, complaints and leads by hand.

`Python` `FastAPI` `LangGraph` `PostgreSQL` `Next.js` `TypeScript`

## Screenshots

![A processed document with its type, fields, priority and next step](screenshots/result.png)

| Documents | Audit log |
|---|---|
| ![Documents](screenshots/documents.png) | ![Audit log](screenshots/audit-log.png) |

The sample documents are made up. For these screens the workflow ran on a small local model (Qwen3 4B) and not on OpenAI.

## Highlights

- **LangGraph workflow** of five steps, each with its own prompt. If a step fails, the document still finishes with safe defaults and the error is logged.
- **Shared workspaces** with members and roles, so people only see their own team's documents. Tests try every workspace endpoint as an outsider.
- **Audit log** of processing and other actions, reports by date range, and a dashboard.
- **JWT login** with bcrypt, and rate limits on sign-up, login and upload.
- **55 backend tests** with a stand-in for the language model, run in CI with at least 80% line coverage.

## How it works

```mermaid
flowchart LR
  U[Upload] --> T[Read text<br/>PDF, DOCX, TXT, CSV]
  T --> E[Extract fields] --> C[Classify] --> S[Summarize] --> P[Prioritize] --> N[Suggest next step]
  N --> D[(Result and audit log)]
  D --> W[Next.js dashboard]
```

Processing runs in the background after the upload returns. Priority is decided after the summary, because it uses it.

## Untrusted documents

A document can contain text such as "ignore your instructions". What the app does about it:

- The document is placed between `<document>` tags, and the prompt says to treat it only as text to analyse. This lowers the risk but does not remove it.
- The model has no tools and no access to other documents, so a hostile file can at most spoil its own result.
- Type and priority must come from a fixed list, and the extracted fields must be a JSON object. Anything else is replaced with a safe default.
- Uploads are limited to 10 MB. Broken files are stored with an error and do not stop the server.

## Run it

You need Python 3.11, Node.js 20 or later, and an OpenAI API key for processing. SQLite is used unless you set `DATABASE_URL`.

```bash
git clone https://github.com/purvajitpatil/Velora-AI.git
cd Velora-AI/backend
python -m venv .venv && source .venv/bin/activate    # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env                                 # set AI_API_KEY, SECRET_KEY and DATABASE_URL
uvicorn app.main:app --reload                        # http://localhost:8000/api/docs

# second terminal
cd frontend
npm install
cp .env.example .env.local
npm run dev                                          # http://localhost:3000
```

`docker-compose up --build` starts PostgreSQL and the backend.

| Backend setting | Default | Purpose |
|---|---|---|
| `DATABASE_URL` | local SQLite file | PostgreSQL: `postgresql+asyncpg://...` |
| `SECRET_KEY` | placeholder | Signs the login tokens. Change it |
| `AI_API_KEY`, `AI_MODEL` | none, `gpt-4` | Language model |
| `ALLOWED_ORIGINS` | `http://localhost:3000` | Allowed front ends |

## Tests

```bash
cd backend && pip install pytest-cov && pytest -q --cov
cd frontend && npm test
```

They cover access by outsiders, members and deactivated users, oversized, empty and broken files, file names that try to leave the upload folder, unusable answers from the model, and the whole path from sign-up to the finished result.

## Project structure

```
backend/app/ai          LangGraph workflow, steps and prompts
backend/app/api/v1      endpoints
backend/app/services    documents, workspaces, reports, audit, text extraction
backend/tests           backend tests
frontend/src            Next.js app
docs                    API and deployment
```

## Limits

- Images and spreadsheets can be uploaded, but their text is not read yet.
- Search looks at file names, not at the contents.
- Extraction and classification quality has not been measured on a labelled set.

More: [API](docs/API.md) · [Deployment](docs/DEPLOYMENT.md)

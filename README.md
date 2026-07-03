# Velora AI — Business Workflow Copilot

> AI-powered document processing and workflow automation for modern businesses.

## The Problem

Businesses waste hours manually processing invoices, support tickets, complaints, and leads. Documents come in different formats, need triage, classification, and routing — all of which is repetitive, error-prone, and slow.

## The Solution

Velora AI is an intelligent copilot that automates the entire document workflow:

1. **Upload** any document (PDF, image, text, spreadsheet)
2. **AI extracts** structured data (vendor, amount, dates, contacts)
3. **Classifies** the document type (invoice, support ticket, complaint, lead)
4. **Prioritizes** urgency (critical, high, medium, low)
5. **Generates** a concise summary
6. **Suggests** the next actionable step
7. **Audits** every action for compliance

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Frontend | Next.js 16, TypeScript, Tailwind CSS v4, React Query |
| Backend | FastAPI, Python 3.11, SQLAlchemy (async), PostgreSQL |
| AI | LangChain, LangGraph, OpenAI GPT-4 |
| Auth | JWT with bcrypt password hashing |
| Deployment | Vercel (frontend + backend) |

## Project Structure

```
velora-ai/
├── frontend/          # Next.js App Router
│   ├── src/
│   │   ├── app/          # Pages (App Router)
│   │   ├── components/   # Reusable UI components
│   │   ├── hooks/        # React Query hooks
│   │   ├── lib/          # API client, auth, theme, validation
│   │   └── types/        # TypeScript types
│   └── ...
├── backend/
│   ├── app/
│   │   ├── api/v1/       # REST API routes
│   │   ├── models/       # SQLAlchemy ORM models
│   │   ├── schemas/      # Pydantic request/response schemas
│   │   ├── services/     # Business logic layer
│   │   ├── ai/           # LangGraph AI workflow
│   │   ├── middleware/    # CORS, rate limiting, logging
│   │   └── utils/        # Security, exceptions
│   ├── tests/            # Pytest tests
│   └── alembic/          # Database migrations
├── docs/                # Documentation
├── docker-compose.yml   # Local dev with PostgreSQL
└── README.md
```

## Quick Start (Local Development)

### Prerequisites

- Node.js 20+
- Python 3.11+
- PostgreSQL 16 (or Docker)
- OpenAI API key

### 1. Clone and Setup

```bash
git clone <repo-url>
cd velora-ai
```

### 2. Backend Setup

```bash
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt

# Copy env file
cp .env.example .env
# Edit .env with your DATABASE_URL and AI_API_KEY

# Run migrations
alembic upgrade head

# Start backend
uvicorn app.main:app --reload
```

### 3. Frontend Setup

```bash
cd frontend
npm install
cp .env.example .env.local
# Edit NEXT_PUBLIC_API_URL if needed

npm run dev
```

### 4. Open the App

- Frontend: http://localhost:3000
- Backend docs: http://localhost:8000/api/docs
- Health check: http://localhost:8000/api/health

### Using Docker

```bash
docker-compose up --build
```

This starts PostgreSQL and the backend. Run the frontend separately with `npm run dev`.

## Key Features

- **🔐 Auth**: Email/password with JWT, role-based access (admin/user)
- **🏢 Workspaces**: Multi-tenant workspaces with member management
- **📄 Document Upload**: Drag-and-drop with validation (type, size)
- **🤖 AI Pipeline**: LangGraph multi-step processing (extract → classify → prioritize → summarize → suggest)
- **📊 Dashboard**: Real-time stats, activity feed, status breakdown
- **🔍 Search**: Full-text search across documents
- **📈 Reports**: Generate workspace analytics with date filtering
- **📋 Audit Logs**: Track every action for compliance
- **🌙 Dark Mode**: Full dark/light theme support
- **📱 Responsive**: Mobile and desktop optimized
- **♿ Accessible**: ARIA labels, keyboard navigation, semantic HTML

## API Endpoints

See [docs/API.md](docs/API.md) for full API reference.

## Deployment

See [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md) for Vercel deployment instructions.

## Running Tests

### Backend

```bash
cd backend
pip install -r requirements.txt
pytest -v
```

### Frontend

```bash
cd frontend
npm test
```

## Environment Variables

### Backend

| Variable | Default | Description |
|----------|---------|-------------|
| `DATABASE_URL` | `postgresql+asyncpg://...` | PostgreSQL connection |
| `SECRET_KEY` | `change-me...` | JWT signing key |
| `JWT_ALGORITHM` | `HS256` | JWT algorithm |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | `60` | Token lifetime |
| `AI_API_KEY` | — | OpenAI API key |
| `AI_MODEL` | `gpt-4` | OpenAI model |
| `ALLOWED_ORIGINS` | `http://localhost:3000` | CORS origins |
| `ENVIRONMENT` | `development` | Runtime environment |
| `LOG_LEVEL` | `INFO` | Logging level |

### Frontend

| Variable | Default | Description |
|----------|---------|-------------|
| `NEXT_PUBLIC_API_URL` | `http://localhost:8000/api/v1` | Backend API URL |

## License

MIT

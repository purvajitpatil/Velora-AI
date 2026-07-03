# Deployment Guide

## Architecture

Velora AI is split into two projects:
- **Frontend** — Next.js 16 App Router (Vercel)
- **Backend** — FastAPI + Python 3.11 (Vercel Serverless Functions or Railway/Fly.io)

## Prerequisites

- [Vercel CLI](https://vercel.com/docs/cli)
- [PostgreSQL](https://vercel.com/docs/storage/vercel-postgres) (Vercel Postgres or Neon.tech)
- [OpenAI API key](https://platform.openai.com/api-keys)

## Environment Variables

### Frontend (`frontend/.env.production`)

| Variable | Description |
|----------|-------------|
| `NEXT_PUBLIC_API_URL` | Backend API base URL (e.g., `https://velora-api.vercel.app/api/v1`) |

### Backend (`backend/.env.production`)

| Variable | Description |
|----------|-------------|
| `DATABASE_URL` | PostgreSQL connection string |
| `SECRET_KEY` | Random secret for JWT signing |
| `JWT_ALGORITHM` | JWT algorithm (default: `HS256`) |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | Token expiry (default: `60`) |
| `AI_API_KEY` | OpenAI API key |
| `AI_MODEL` | OpenAI model (default: `gpt-4`) |
| `ALLOWED_ORIGINS` | Comma-separated CORS origins |
| `ENVIRONMENT` | `production` |
| `LOG_LEVEL` | `INFO` |

## Deploy Backend to Vercel

1. Install Vercel CLI: `npm i -g vercel`
2. Navigate to `backend/`
3. Run `vercel login`
4. Run `vercel --prod`
5. Add environment variables in Vercel dashboard
6. Set build command: `pip install -r requirements.txt`
7. Set output directory: `.`

Note: FastAPI on Vercel uses Serverless Functions. Cold starts may occur. Consider using Railway or Fly.io for consistently warm workers.

## Deploy Frontend to Vercel

1. Navigate to `frontend/`
2. Run `npm install`
3. Run `vercel --prod`
4. Add `NEXT_PUBLIC_API_URL` pointing to your backend URL

## Alternative: Docker Compose (Local)

```bash
docker-compose up --build
```

This starts PostgreSQL and the backend. Run the frontend separately:

```bash
cd frontend && npm run dev
```

## Database Migrations

```bash
cd backend
alembic upgrade head
```

## Production Checklist

- [ ] Set strong `SECRET_KEY`
- [ ] Enable HTTPS
- [ ] Configure proper CORS origins
- [ ] Set up database backups
- [ ] Monitor with Sentry (`SENTRY_DSN`)
- [ ] Rate limiting enabled by default
- [ ] Audit logging active

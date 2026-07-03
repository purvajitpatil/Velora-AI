import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.config import settings
from app.database import engine, Base
from app.middleware.cors import setup_cors
from app.middleware.rate_limit import setup_rate_limiting
from app.middleware.logging import setup_logging
from app.api.v1.router import router as v1_router
from app.utils.exceptions import global_exception_handler

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    setup_logging()
    logger.info("Starting Velora AI backend...")
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    logger.info("Database tables created/verified")
    yield
    await engine.dispose()
    logger.info("Shutting down Velora AI backend...")


app = FastAPI(
    title="Velora AI - Business Workflow Copilot",
    description="AI-powered document processing and workflow automation API",
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/api/docs",
)

setup_cors(app)
setup_rate_limiting(app)

app.add_exception_handler(Exception, global_exception_handler)

app.include_router(v1_router)


@app.get("/api/health")
async def health_check():
    return {"status": "healthy", "version": "1.0.0", "environment": settings.ENVIRONMENT}


@app.get("/")
async def root():
    return {"message": "Velora AI API", "docs": "/api/docs"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)

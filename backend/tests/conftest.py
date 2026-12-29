import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from langchain_core.messages import AIMessage
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker

import app.database as database
from app.ai import nodes
from app.database import Base
from app.main import app
from app.middleware.rate_limit import limiter
from app.utils.security import hash_password

TEST_DATABASE_URL = "sqlite+aiosqlite:///./test.db"


@pytest_asyncio.fixture
async def db_session():
    engine = create_async_engine(TEST_DATABASE_URL, echo=False)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    session_local = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    async with session_local() as session:
        yield session

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
    await engine.dispose()


@pytest_asyncio.fixture
async def test_user(db_session: AsyncSession):
    from app.models.user import User, UserRole
    user = User(
        email="test@example.com",
        password_hash=hash_password("password123"),
        name="Test User",
        role=UserRole.USER,
    )
    db_session.add(user)
    await db_session.flush()
    await db_session.refresh(user)
    return user


@pytest_asyncio.fixture
async def test_admin(db_session: AsyncSession):
    from app.models.user import User, UserRole
    user = User(
        email="admin@example.com",
        password_hash=hash_password("admin123"),
        name="Admin User",
        role=UserRole.ADMIN,
    )
    db_session.add(user)
    await db_session.flush()
    await db_session.refresh(user)
    return user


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
    limiter.reset()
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

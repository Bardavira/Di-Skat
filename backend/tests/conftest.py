import asyncio

import pytest
import sqlalchemy as sa
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from app.db import Base, get_db
from app.main import app
from app.models_db import user as _  # register User with Base.metadata

TEST_DB_URL = "postgresql+asyncpg://postgres:postgres@localhost:5432/thisskat_test"


def _run_sync(coro):
    """Run a coroutine in a fresh event loop (for synchronous fixtures)."""
    asyncio.run(coro)


@pytest.fixture(scope="session", autouse=True)
def _tables():
    """Create all tables once; drop them after the full session.

    Synchronous so it avoids pytest-asyncio event-loop scope conflicts.
    """
    async def _create():
        engine = create_async_engine(TEST_DB_URL)
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
        await engine.dispose()

    async def _drop():
        engine = create_async_engine(TEST_DB_URL)
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.drop_all)
        await engine.dispose()

    _run_sync(_create())
    yield
    _run_sync(_drop())


@pytest.fixture
async def client():
    """HTTP client; get_db yields a fresh test-DB session per request."""
    engine = create_async_engine(TEST_DB_URL)
    session_factory = async_sessionmaker(engine, expire_on_commit=False)

    async def _get_db_override():
        async with session_factory() as session:
            yield session

    app.dependency_overrides[get_db] = _get_db_override
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as c:
        yield c
    app.dependency_overrides.clear()
    await engine.dispose()


@pytest.fixture
async def test_user():
    """Insert a test user; delete it after the test."""
    from app.models_db.user import User

    engine = create_async_engine(TEST_DB_URL)
    session_factory = async_sessionmaker(engine, expire_on_commit=False)

    async with session_factory() as session:
        u = User(email="test@thisskat.com", password_hash="testpass")
        session.add(u)
        await session.commit()
        await session.refresh(u)  # load id before session closes

    yield u  # detached object — attributes already in memory

    async with session_factory() as session:
        await session.execute(
            sa.delete(User).where(User.email == "test@thisskat.com")
        )
        await session.commit()
    await engine.dispose()

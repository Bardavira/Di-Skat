import asyncio

import pytest
import sqlalchemy as sa
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from app.db import Base, get_db
from app.main import app
from app.models_db import user as _  # register User with Base.metadata
from app.models_db import game as _game  # register Game with Base.metadata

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

    from app.models_db.game import Game
    async with session_factory() as session:
        # delete games first to satisfy the FK constraint
        await session.execute(sa.delete(Game).where(Game.user_id == u.id))
        # clean up the "other" user created in isolation tests
        other = await session.scalar(
            sa.select(User).where(User.email == "other@thisskat.com")
        )
        if other:
            await session.execute(sa.delete(Game).where(Game.user_id == other.id))
            await session.execute(
                sa.delete(User).where(User.email == "other@thisskat.com")
            )
        await session.execute(
            sa.delete(User).where(User.email == "test@thisskat.com")
        )
        await session.commit()
    await engine.dispose()


@pytest.fixture
async def auth_token(client: AsyncClient, test_user) -> str:
    resp = await client.post(
        "/api/v1/auth/login",
        json={"email": test_user.email, "password": "testpass"},
    )
    return resp.json()["access_token"]

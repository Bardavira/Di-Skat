"""Tests for POST /api/v1/auth/register."""
import pytest
import sqlalchemy as sa
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

TEST_DB_URL = "postgresql+asyncpg://postgres:postgres@localhost:5432/thisskat_test"


@pytest.fixture
async def cleanup_emails():
    """Yield a list; after the test, delete all users whose email is in that list."""
    emails: list[str] = []
    yield emails
    engine = create_async_engine(TEST_DB_URL)
    factory = async_sessionmaker(engine, expire_on_commit=False)
    from app.models_db.game import Game
    from app.models_db.user import User
    async with factory() as session:
        for email in emails:
            user = await session.scalar(sa.select(User).where(User.email == email))
            if user:
                await session.execute(sa.delete(Game).where(Game.user_id == user.id))
                await session.execute(sa.delete(User).where(User.email == email))
        await session.commit()
    await engine.dispose()


async def test_register_creates_user_and_returns_token(
    client: AsyncClient, cleanup_emails: list
) -> None:
    email = "new_reg@thisskat.com"
    cleanup_emails.append(email)
    resp = await client.post(
        "/api/v1/auth/register",
        json={"email": email, "password": "secret123"},
    )
    assert resp.status_code == 201
    body = resp.json()
    assert "access_token" in body
    assert body["token_type"] == "bearer"
    assert body["user"]["email"] == email


async def test_register_duplicate_email_returns_409(
    client: AsyncClient, cleanup_emails: list
) -> None:
    email = "dup_reg@thisskat.com"
    cleanup_emails.append(email)
    await client.post("/api/v1/auth/register", json={"email": email, "password": "secret123"})
    resp = await client.post("/api/v1/auth/register", json={"email": email, "password": "secret123"})
    assert resp.status_code == 409
    assert "already registered" in resp.json()["detail"]


async def test_register_short_password_returns_422(client: AsyncClient) -> None:
    resp = await client.post(
        "/api/v1/auth/register",
        json={"email": "short@thisskat.com", "password": "abc"},
    )
    assert resp.status_code == 422


async def test_register_invalid_email_returns_422(client: AsyncClient) -> None:
    resp = await client.post(
        "/api/v1/auth/register",
        json={"email": "not-an-email", "password": "validpass"},
    )
    assert resp.status_code == 422


async def test_register_then_login_works(
    client: AsyncClient, cleanup_emails: list
) -> None:
    email = "flow_reg@thisskat.com"
    cleanup_emails.append(email)
    await client.post("/api/v1/auth/register", json={"email": email, "password": "mypass99"})
    resp = await client.post("/api/v1/auth/login", json={"email": email, "password": "mypass99"})
    assert resp.status_code == 200
    assert "access_token" in resp.json()


async def test_register_does_not_overwrite_existing_user(
    client: AsyncClient, cleanup_emails: list
) -> None:
    email = "safe_reg@thisskat.com"
    cleanup_emails.append(email)
    await client.post("/api/v1/auth/register", json={"email": email, "password": "firstpass"})
    await client.post("/api/v1/auth/register", json={"email": email, "password": "secondpass"})
    # Original password still works
    resp = await client.post("/api/v1/auth/login", json={"email": email, "password": "firstpass"})
    assert resp.status_code == 200

import json
from pathlib import Path

import pytest
from httpx import AsyncClient

from app.models_db.user import User

FIXTURES = Path(__file__).parent / "fixtures" / "sample_games.json"


@pytest.fixture
def sample_games() -> list[dict]:
    return json.loads(FIXTURES.read_text())


async def test_upload_requires_auth(client: AsyncClient, sample_games: list[dict]) -> None:
    resp = await client.post("/api/v1/games", json=sample_games)
    assert resp.status_code == 401


async def test_upload_single_game(
    client: AsyncClient, test_user: User, auth_token: str, sample_games: list[dict]
) -> None:
    resp = await client.post(
        "/api/v1/games",
        json=[sample_games[0]],
        headers={"Authorization": f"Bearer {auth_token}"},
    )
    assert resp.status_code == 200
    body = resp.json()
    assert len(body["loaded"]) == 1
    assert body["errors"] == []


async def test_upload_list_of_games(
    client: AsyncClient, test_user: User, auth_token: str, sample_games: list[dict]
) -> None:
    resp = await client.post(
        "/api/v1/games",
        json=sample_games,
        headers={"Authorization": f"Bearer {auth_token}"},
    )
    assert resp.status_code == 200
    body = resp.json()
    assert len(body["loaded"]) == 5
    assert body["errors"] == []


async def test_upload_malformed_game_returns_errors_array(
    client: AsyncClient, test_user: User, auth_token: str, sample_games: list[dict]
) -> None:
    bad = {
        "game_id": "BAD",
        "players": ["A", "B", "C"],
        "declarer": 0,
        "bids": [],
        "hands": [[999, 1000]],
        "declarer_hand": [],
        "game": {"type": "c"},
        "result": {"won": True},
    }
    payload = [sample_games[0], bad, sample_games[1]]
    resp = await client.post(
        "/api/v1/games",
        json=payload,
        headers={"Authorization": f"Bearer {auth_token}"},
    )
    assert resp.status_code == 200
    body = resp.json()
    assert len(body["loaded"]) == 2
    assert len(body["errors"]) == 1
    assert body["errors"][0]["index"] == 1


async def test_list_games_returns_users_games_only(
    client: AsyncClient, test_user: User, auth_token: str, sample_games: list[dict]
) -> None:
    # Upload 3 games for test_user
    await client.post(
        "/api/v1/games",
        json=sample_games[:3],
        headers={"Authorization": f"Bearer {auth_token}"},
    )

    # Create a second user and upload 2 games as them
    from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine
    from app.models_db.user import User as UserModel

    TEST_DB_URL = "postgresql+asyncpg://postgres:postgres@localhost:5432/thisskat_test"
    engine = create_async_engine(TEST_DB_URL)
    factory = async_sessionmaker(engine, expire_on_commit=False)
    async with factory() as s:
        u2 = UserModel(email="other@thisskat.com", password_hash="pass")
        s.add(u2)
        await s.commit()
    await engine.dispose()

    login2 = await client.post(
        "/api/v1/auth/login",
        json={"email": "other@thisskat.com", "password": "pass"},
    )
    token2 = login2.json()["access_token"]
    await client.post(
        "/api/v1/games",
        json=sample_games[3:],
        headers={"Authorization": f"Bearer {token2}"},
    )

    # test_user must only see their own 3 games
    resp = await client.get(
        "/api/v1/games",
        headers={"Authorization": f"Bearer {auth_token}"},
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["total"] == 3
    assert len(body["items"]) == 3

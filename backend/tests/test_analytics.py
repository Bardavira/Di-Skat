import json
import pathlib

import pytest
from httpx import AsyncClient

from app.analytics.metrics import avg_points, overall_win_rate, win_rate_by_trump
from app.domain.game import Game as DomainGame


def _make_game(type_: str, won: bool, points: int | None = None) -> dict:
    return {
        "game_id": "X",
        "players": ["A", "B", "C"],
        "declarer": 0,
        "bids": [18, 0, 0],
        "declarer_hand": [4, 12, 20, 28, 7, 3, 6, 5, 2, 23],
        "hands": [
            [4, 12, 20, 28, 7, 3, 6, 5, 2, 23],
            [0, 8, 16, 24, 15, 11, 19, 27, 21, 29],
            [10, 18, 26, 14, 22, 30, 13, 25, 17, 31],
        ],
        "game": {"type": type_},
        "result": {"won": won, **({"points": points} if points is not None else {})},
    }


def test_overall_win_rate_empty():
    assert overall_win_rate([]) == 0.0


def test_overall_win_rate_basic():
    games = [DomainGame(_make_game("c", won)) for won in [True, True, True, False, False]]
    assert overall_win_rate(games) == pytest.approx(0.6)


def test_win_rate_by_trump():
    games = [
        DomainGame(_make_game("c", True)),
        DomainGame(_make_game("c", False)),
        DomainGame(_make_game("g", True)),
    ]
    result = win_rate_by_trump(games)
    assert result["c"] == pytest.approx(0.5)
    assert result["g"] == pytest.approx(1.0)


def test_avg_points_excludes_null():
    games = [
        DomainGame(_make_game("c", True, points=70)),
        DomainGame(_make_game("n", False)),
    ]
    assert avg_points(games) == pytest.approx(70.0)


@pytest.mark.asyncio
async def test_dashboard_requires_auth(client: AsyncClient):
    resp = await client.get("/api/v1/analytics/dashboard")
    assert resp.status_code == 401


@pytest.mark.asyncio
async def test_dashboard_happy_path(client: AsyncClient, auth_token):
    fixture = pathlib.Path(__file__).parent / "fixtures" / "sample_games.json"
    games = json.loads(fixture.read_text())
    await client.post(
        "/api/v1/games",
        json=games,
        headers={"Authorization": f"Bearer {auth_token}"},
    )

    resp = await client.get(
        "/api/v1/analytics/dashboard?filter=all",
        headers={"Authorization": f"Bearer {auth_token}"},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["total_games"] == 5
    assert "overall_win_rate" in data
    assert "win_rate_by_trump" in data
    assert "win_rate_trend" in data
    assert "blunder_counts" in data

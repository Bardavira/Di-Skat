from datetime import date

from app.analytics.dataframes import games_to_dataframe, trend_from_dataframe
from app.domain.game import Game

# Jc Js Jh Jd Ac Tc Kc Qc 9c Ah — 4 Jacks, 2 Aces, clubs×5
RICH_HAND = [4, 12, 20, 28, 7, 3, 6, 5, 2, 23]

# 7c 8c 7s 8s 7h 8h 7d 8d 9s 9h — 0 Jacks, 0 Aces, max suit×3
WEAK_HAND = [0, 1, 8, 9, 16, 17, 24, 25, 10, 18]


def _make_game(hand: list[int], won: bool = True) -> Game:
    return Game({
        "game_id": "T",
        "players": ["A", "B", "C"],
        "declarer": 0,
        "bids": [18, 0, 0],
        "declarer_hand": hand,
        "hands": [
            hand,
            [0, 8, 16, 24, 15, 11, 19, 27, 21, 29],
            [10, 18, 26, 14, 22, 30, 13, 25, 17, 31],
        ],
        "game": {"type": "c"},
        "result": {"won": won},
    })


def test_games_to_dataframe_basic_shape():
    games = [_make_game(RICH_HAND, won=True), _make_game(WEAK_HAND, won=False)]
    dates = [date(2024, 1, 1), date(2024, 1, 2)]
    df = games_to_dataframe(games, dates)

    assert list(df.columns) == [
        "game_id", "game_type", "declarer_won", "declarer_points",
        "n_jacks", "n_aces", "longest_suit", "created_at",
    ]
    assert len(df) == 2
    assert df.iloc[0]["n_jacks"] == 4
    assert df.iloc[0]["n_aces"] == 2
    assert df.iloc[0]["longest_suit"] == 5
    assert df.iloc[0]["created_at"] == date(2024, 1, 1)
    assert df.iloc[1]["n_jacks"] == 0
    assert df.iloc[1]["declarer_won"] == False


def test_trend_from_dataframe_cumulative_win_rate():
    games = [
        _make_game(RICH_HAND, won=True),
        _make_game(WEAK_HAND, won=False),
        _make_game(RICH_HAND, won=True),
    ]
    dates = [date(2024, 1, 1), date(2024, 1, 2), date(2024, 1, 3)]
    df = games_to_dataframe(games, dates)
    trend = trend_from_dataframe(df)

    assert len(trend) == 3
    assert trend[0]["win_rate"] == 1.0
    assert trend[1]["win_rate"] == 0.5
    assert trend[2]["win_rate"] == round(2 / 3, 4)
    assert trend[0]["date"] == "2024-01-01"

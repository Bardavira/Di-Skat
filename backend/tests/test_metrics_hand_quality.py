"""Unit tests for hand-quality metric functions.

Hand encoding: card n → suit = SUITS[n // 8], rank = RANKS[n % 8]
SUITS = ["c", "s", "h", "d"]
RANKS = ["7", "8", "9", "T", "J", "Q", "K", "A"]

Known hand [4,12,20,28, 7, 3, 6, 5, 2,23]:
  Jc Js Jh Jd  Ac Tc Kc Qc 9c Ah
  → 4 Jacks, 2 Aces, longest non-Jack suit = clubs (5 cards)  → rich

Weak hand [0,1,8,9,16,17,24,25,10,18]:
  7c 8c 7s 8s 7h 8h 7d 8d 9h 9h  (no Jacks, longest suit = 2 cards) → not rich
"""

import pytest

from app.analytics.metrics import (
    avg_aces_per_hand,
    avg_jacks_per_hand,
    avg_longest_suit,
    hand_quality,
    rich_hands_pct,
)
from app.domain.game import Game


def _make_game(declarer_hand: list[int], type_: str = "c", won: bool = True) -> dict:
    return {
        "game_id": "T",
        "players": ["A", "B", "C"],
        "declarer": 0,
        "bids": [18, 0, 0],
        "declarer_hand": declarer_hand,
        "hands": [
            declarer_hand,
            [0, 8, 16, 24, 15, 11, 19, 27, 21, 29],
            [10, 18, 26, 14, 22, 30, 13, 25, 17, 31],
        ],
        "game": {"type": type_},
        "result": {"won": won},
    }


# Known hands
RICH_HAND = [4, 12, 20, 28, 7, 3, 6, 5, 2, 23]   # 4J, 2A, clubs×5
WEAK_HAND = [0, 1, 8, 9, 16, 17, 24, 25, 10, 18]  # 0J, 0A, max suit×2


def test_avg_jacks_empty_returns_zero():
    assert avg_jacks_per_hand([]) == 0.0


def test_avg_jacks_basic():
    games = [Game(_make_game(RICH_HAND)), Game(_make_game(WEAK_HAND))]
    # (4 + 0) / 2 = 2.0
    assert avg_jacks_per_hand(games) == pytest.approx(2.0)


def test_avg_aces_basic():
    games = [Game(_make_game(RICH_HAND)), Game(_make_game(WEAK_HAND))]
    # (2 + 0) / 2 = 1.0
    assert avg_aces_per_hand(games) == pytest.approx(1.0)


def test_avg_longest_suit_excludes_jacks():
    games = [Game(_make_game(RICH_HAND))]
    # clubs non-Jack cards: Ac Tc Kc Qc 9c = 5; jacks not counted
    assert avg_longest_suit(games) == pytest.approx(5.0)


def test_avg_longest_suit_weak_hand():
    games = [Game(_make_game(WEAK_HAND))]
    # 7c 8c → clubs=2, 7s 8s → spades=2, 7h 8h 9h → hearts=3 (wait, re-check)
    # WEAK_HAND = [0,1,8,9,16,17,24,25,10,18]
    # 0=7c,1=8c, 8=7s,9=8s, 16=7h,17=8h, 24=7d,25=8d, 10=9h,18=9h
    # hearts: 7h(16) 8h(17) 9h(10) 9h(18) → that's 4 heart non-Jack cards
    # Actually 10=suit h(10//8=1→s), rank 9(10%8=2)→ 9s; 18=suit h(18//8=2), rank 9(18%8=2)→9h
    # Re-decode: 0=7c,1=8c, 8=7s,9=8s, 16=7h,17=8h, 24=7d,25=8d, 10=9s,18=9h
    # clubs=2, spades=3(7s,8s,9s), hearts=3(7h,8h,9h), diamonds=2 → max=3
    assert avg_longest_suit(games) == pytest.approx(3.0)


def test_rich_hands_pct_jack_threshold():
    # RICH_HAND has 4 jacks → >= 2 → rich
    games = [Game(_make_game(RICH_HAND))]
    assert rich_hands_pct(games) == pytest.approx(1.0)


def test_rich_hands_pct_suit_length_threshold():
    # RICH_HAND: clubs=5 (>=5) → rich even without jacks threshold
    # WEAK_HAND: 0 jacks, max suit=3 → not rich
    games = [Game(_make_game(RICH_HAND)), Game(_make_game(WEAK_HAND))]
    assert rich_hands_pct(games) == pytest.approx(0.5)


def test_hand_quality_aggregator_shape():
    games = [Game(_make_game(RICH_HAND))]
    result = hand_quality(games)
    assert set(result.keys()) == {"avg_jacks", "avg_aces", "avg_longest_suit", "rich_hands_pct"}
    assert all(isinstance(v, float) for v in result.values())

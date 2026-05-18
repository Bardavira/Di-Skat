from __future__ import annotations

from datetime import date

from app.domain.game import Game


def overall_win_rate(games: list[Game]) -> float:
    if not games:
        return 0.0
    return sum(1 for g in games if g.declarer_won()) / len(games)


def win_rate_by_trump(games: list[Game]) -> dict[str, float]:
    buckets: dict[str, list[bool]] = {}
    for g in games:
        t = g.game["type"]
        buckets.setdefault(t, []).append(g.declarer_won())
    return {t: sum(wins) / len(wins) for t, wins in buckets.items()}


def avg_points(games: list[Game]) -> float:
    # excludes null games; returns 0.0 when no points data available
    scored = [
        g.result["points"]
        for g in games
        if not g.is_null() and g.result.get("points") is not None
    ]
    return sum(scored) / len(scored) if scored else 0.0


def win_rate_trend(games: list[Game], dates: list[date]) -> list[dict]:
    pairs = sorted(zip(dates, games), key=lambda x: x[0])
    results = []
    wins = 0
    for i, (d, g) in enumerate(pairs, 1):
        wins += int(g.declarer_won())
        results.append({"date": d.isoformat(), "win_rate": round(wins / i, 4)})
    return results


def avg_jacks_per_hand(games: list[Game]) -> float:
    """Average number of Jacks in the declarer's hand across games."""
    if not games:
        return 0.0
    return sum(g.get_declarer_hand().count_jacks() for g in games) / len(games)


def avg_aces_per_hand(games: list[Game]) -> float:
    """Average number of Aces in the declarer's hand across games."""
    if not games:
        return 0.0
    return sum(
        sum(1 for c in g.get_declarer_hand().cards if c.rank == "A")
        for g in games
    ) / len(games)


def avg_longest_suit(games: list[Game]) -> float:
    """Average length of the longest non-Jack suit in the declarer's hand.
    Jacks are excluded because they are trumps in suit/grand games and do
    not represent a positional suit length for hand-strength purposes."""
    if not games:
        return 0.0
    return sum(
        max(g.get_declarer_hand().count_suit(s) for s in ("c", "s", "h", "d"))
        for g in games
    ) / len(games)


def rich_hands_pct(games: list[Game]) -> float:
    """Percentage (0.0–1.0) of games where the declarer had a 'rich' hand:
    >= 2 Jacks OR longest non-Jack suit >= 5 cards. Common heuristic in
    Skat literature for evaluating raw hand strength before bidding."""
    if not games:
        return 0.0

    def _rich(hand) -> bool:
        return (hand.count_jacks() >= 2 or
                max(hand.count_suit(s) for s in ("c", "s", "h", "d")) >= 5)

    return sum(1 for g in games if _rich(g.get_declarer_hand())) / len(games)


def hand_quality(games: list[Game]) -> dict:
    """Aggregator returning all four hand-quality metrics as one dict."""
    return {
        "avg_jacks":        avg_jacks_per_hand(games),
        "avg_aces":         avg_aces_per_hand(games),
        "avg_longest_suit": avg_longest_suit(games),
        "rich_hands_pct":   rich_hands_pct(games),
    }


def blunder_counts(games: list[Game]) -> dict[str, int]:
    """
    Heuristic blunder estimates derived from loss count.
    TODO: replace with real trick-level detection once tricks are stored.
    Coefficients (0.55 / 0.40 / 0.25) are placeholder proportions for the
    academic prototype and should not be treated as empirical data.
    """
    games_lost = sum(1 for g in games if not g.declarer_won())
    return {
        "missed_void":    round(games_lost * 0.55),
        "incorrect_lead": round(games_lost * 0.40),
        "caught_with_10": round(games_lost * 0.25),
    }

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


def blunder_counts(games: list[Game]) -> dict[str, int]:
    # TODO: implement blunder detection once trick data is available
    return {"overbid": 0, "lost_with_jacks": 0, "schneider_missed": 0}

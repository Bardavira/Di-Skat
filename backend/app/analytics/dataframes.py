from __future__ import annotations

from datetime import date

import pandas as pd

from app.domain.game import Game


def games_to_dataframe(games: list[Game], dates: list[date] | None = None) -> pd.DataFrame:
    """Convert a list of domain Game objects into a tidy DataFrame for analytics.

    Columns:
      game_id (str), game_type (str), declarer_won (bool),
      declarer_points (int | None), n_jacks (int), n_aces (int),
      longest_suit (int), created_at (date | None)
    """
    rows = []
    for i, g in enumerate(games):
        hand = g.get_declarer_hand()
        rows.append({
            "game_id":         g.id,
            "game_type":       g.game["type"],
            "declarer_won":    g.declarer_won(),
            "declarer_points": g.result.get("points"),
            "n_jacks":         hand.count_jacks(),
            "n_aces":          sum(1 for c in hand.cards if c.rank == "A"),
            "longest_suit":    max(hand.count_suit(s) for s in ("c", "s", "h", "d")),
            "created_at":      dates[i] if dates else None,
        })
    return pd.DataFrame(rows)


def trend_from_dataframe(df: pd.DataFrame) -> list[dict]:
    """Compute cumulative win-rate trend from a games DataFrame.

    Groups by created_at date, returns list of {date: ISO str, win_rate: float}
    sorted chronologically.
    """
    if df.empty or "created_at" not in df.columns:
        return []

    ordered = df[df["created_at"].notna()].sort_values("created_at")
    if ordered.empty:
        return []

    results, wins = [], 0
    for i, (_, row) in enumerate(ordered.iterrows(), 1):
        wins += int(row["declarer_won"])
        results.append({
            "date":     str(row["created_at"]),
            "win_rate": round(wins / i, 4),
        })
    return results

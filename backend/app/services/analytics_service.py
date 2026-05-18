import uuid
from datetime import datetime, timedelta, timezone

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.analytics.dataframes import games_to_dataframe, trend_from_dataframe
from app.analytics.metrics import (
    avg_points,
    blunder_counts,
    hand_quality,
    overall_win_rate,
    win_rate_by_trump,
    win_rate_trend,
)
from app.domain.game import Game as DomainGame
from app.models_db.game import Game as GameRow

VALID_FILTERS = {"all", "last_30_days", "grand", "suit_games"}


async def get_dashboard(db: AsyncSession, user_id: uuid.UUID, filter: str) -> dict:
    stmt = select(GameRow).where(GameRow.user_id == user_id)

    if filter == "last_30_days":
        cutoff = datetime.now(timezone.utc) - timedelta(days=30)
        stmt = stmt.where(GameRow.created_at >= cutoff)
    elif filter == "grand":
        stmt = stmt.where(GameRow.game_type == "g")
    elif filter == "suit_games":
        stmt = stmt.where(GameRow.game_type.in_(["c", "s", "h", "d"]))

    stmt = stmt.order_by(GameRow.created_at)
    rows = list(await db.scalars(stmt))

    games = [DomainGame(row.raw_json) for row in rows]
    dates = [row.created_at.date() for row in rows]

    df = games_to_dataframe(games, dates)

    return {
        "filter": filter,
        "total_games": len(games),
        "overall_win_rate": overall_win_rate(games),
        "avg_points": avg_points(games),
        "win_rate_by_trump": win_rate_by_trump(games),
        "win_rate_trend": trend_from_dataframe(df),
        "blunder_counts": blunder_counts(games),
        "hand_quality": hand_quality(games),
    }

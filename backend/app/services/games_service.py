import logging
import uuid

from sqlalchemy.ext.asyncio import AsyncSession

from app.domain.game import Game as DomainGame
from app.models_db.game import Game
from app.schemas.game import GameOut, GameUpload

logger = logging.getLogger(__name__)


async def parse_and_store(
    db: AsyncSession,
    user_id: uuid.UUID,
    payload: list[GameUpload],
) -> tuple[list[GameOut], list[dict]]:
    to_insert: list[Game] = []
    errors: list[dict] = []

    for i, upload in enumerate(payload):
        try:
            domain = DomainGame(upload.model_dump())
            to_insert.append(Game(
                user_id=user_id,
                external_game_id=str(upload.game_id),
                declarer_position=upload.declarer,
                game_type=upload.game["type"],
                declarer_won=domain.declarer_won(),
                declarer_points=None,
                raw_json=upload.model_dump(),
            ))
        except Exception as exc:
            logger.warning("game[%d] parse error: %s", i, exc)
            errors.append({"index": i, "message": str(exc)})

    for game in to_insert:
        db.add(game)
    if to_insert:
        await db.commit()

    return [GameOut.model_validate(g) for g in to_insert], errors

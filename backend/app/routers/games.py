from fastapi import APIRouter, Depends, Query
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db import get_db
from app.models_db.game import Game
from app.models_db.user import User
from app.routers.auth import get_current_user
from app.schemas.game import GameOut, GameUploadList, ListResponse, UploadResponse
from app.services.games_service import parse_and_store

router = APIRouter(prefix="/api/v1/games", tags=["games"])


@router.post("", response_model=UploadResponse)
async def upload_games(
    body: GameUploadList,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> UploadResponse:
    loaded, errors = await parse_and_store(db, current_user.id, body)
    return UploadResponse(loaded=loaded, errors=errors)


@router.get("", response_model=ListResponse)
async def list_games(
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> ListResponse:
    total = await db.scalar(
        select(func.count()).select_from(Game).where(Game.user_id == current_user.id)
    )
    rows = await db.scalars(
        select(Game)
        .where(Game.user_id == current_user.id)
        .order_by(Game.created_at.desc())
        .limit(limit)
        .offset(offset)
    )
    return ListResponse(items=[GameOut.model_validate(g) for g in rows], total=total or 0)

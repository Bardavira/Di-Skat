import uuid
from datetime import datetime
from typing import Annotated, Any

from pydantic import BaseModel, BeforeValidator


class GameUpload(BaseModel):
    game_id: Any
    players: list[Any]
    declarer: int
    bids: list[Any]
    hands: list[list[int]]
    declarer_hand: list[int]
    game: dict[str, Any]
    result: dict[str, Any]


def _coerce_to_list(v: Any) -> list:
    return [v] if isinstance(v, dict) else v


GameUploadList = Annotated[list[GameUpload], BeforeValidator(_coerce_to_list)]


class GameOut(BaseModel):
    id: uuid.UUID
    external_game_id: str
    declarer_position: int
    game_type: str
    declarer_won: bool
    declarer_points: int | None
    created_at: datetime

    model_config = {"from_attributes": True}


class UploadResponse(BaseModel):
    loaded: list[GameOut]
    errors: list[dict[str, Any]]


class ListResponse(BaseModel):
    items: list[GameOut]
    total: int

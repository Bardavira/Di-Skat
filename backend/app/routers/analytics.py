from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.db import get_db
from app.models_db.user import User
from app.routers.auth import get_current_user
from app.services.analytics_service import VALID_FILTERS, get_dashboard

router = APIRouter(prefix="/api/v1/analytics", tags=["analytics"])


@router.get("/dashboard")
async def dashboard(
    filter: str = Query("all"),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> dict:
    if filter not in VALID_FILTERS:
        filter = "all"
    return await get_dashboard(db, current_user.id, filter)

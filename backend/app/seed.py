"""Idempotent seed script — creates the three demo users if they don't exist.

Run once after `alembic upgrade head`:
    python -m app.seed
Credentials are intentionally plaintext (v1 academic project).
"""
import asyncio

from sqlalchemy import select

from app.db import AsyncSessionLocal
from app.models_db.user import User

SEED_USERS = [
    {"email": "demo@thisskat.com",    "password_hash": "demo123"},
    {"email": "player1@thisskat.com", "password_hash": "skat2026"},
    {"email": "admin@thisskat.com",   "password_hash": "admin123"},
]


async def seed() -> None:
    async with AsyncSessionLocal() as session:
        for data in SEED_USERS:
            exists = await session.scalar(
                select(User).where(User.email == data["email"])
            )
            if not exists:
                session.add(User(**data))
        await session.commit()
        print("Seed complete.")


if __name__ == "__main__":
    asyncio.run(seed())

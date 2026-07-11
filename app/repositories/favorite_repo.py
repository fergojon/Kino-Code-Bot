from __future__ import annotations

from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.favorite import Favorite
from app.models.movie import Movie


class FavoriteRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def is_favorite(self, user_id: int, movie_id: int) -> bool:
        result = await self.session.execute(
            select(Favorite.id).where(Favorite.user_id == user_id, Favorite.movie_id == movie_id)
        )
        return result.scalar_one_or_none() is not None

    async def add(self, user_id: int, movie_id: int) -> bool:
        if await self.is_favorite(user_id, movie_id):
            return False
        self.session.add(Favorite(user_id=user_id, movie_id=movie_id))
        await self.session.flush()
        return True

    async def remove(self, user_id: int, movie_id: int) -> bool:
        result = await self.session.execute(
            delete(Favorite).where(Favorite.user_id == user_id, Favorite.movie_id == movie_id)
        )
        await self.session.flush()
        return result.rowcount > 0

    async def list_for_user(self, user_id: int) -> list[Favorite]:
        result = await self.session.execute(
            select(Favorite)
            .options(selectinload(Favorite.movie).selectinload(Movie.categories))
            .where(Favorite.user_id == user_id)
            .order_by(Favorite.created_at.desc())
        )
        return list(result.scalars().all())

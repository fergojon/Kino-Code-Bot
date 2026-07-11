from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.episode import Episode


class EpisodeRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get(self, episode_id: int) -> Episode | None:
        return await self.session.get(Episode, episode_id)

    async def get_by_code(self, code: str) -> Episode | None:
        result = await self.session.execute(select(Episode).where(Episode.code == code.strip()))
        return result.scalar_one_or_none()

    async def code_exists(self, code: str) -> bool:
        result = await self.session.execute(select(Episode.id).where(Episode.code == code.strip()))
        return result.scalar_one_or_none() is not None

    async def list_seasons(self, movie_id: int) -> list[int]:
        result = await self.session.execute(
            select(Episode.season_number).where(Episode.movie_id == movie_id).distinct().order_by(
                Episode.season_number
            )
        )
        return [row[0] for row in result.all()]

    async def list_by_season(self, movie_id: int, season_number: int) -> list[Episode]:
        result = await self.session.execute(
            select(Episode)
            .where(Episode.movie_id == movie_id, Episode.season_number == season_number)
            .order_by(Episode.episode_number)
        )
        return list(result.scalars().all())

    async def create(
        self,
        *,
        movie_id: int,
        season_number: int,
        episode_number: int,
        code: str,
        channel_id: int,
        channel_message_id: int,
    ) -> Episode:
        episode = Episode(
            movie_id=movie_id,
            season_number=season_number,
            episode_number=episode_number,
            code=code.strip(),
            channel_id=channel_id,
            channel_message_id=channel_message_id,
        )
        self.session.add(episode)
        await self.session.flush()
        return episode

    async def delete(self, episode_id: int) -> bool:
        episode = await self.get(episode_id)
        if episode is None:
            return False
        await self.session.delete(episode)
        await self.session.flush()
        return True

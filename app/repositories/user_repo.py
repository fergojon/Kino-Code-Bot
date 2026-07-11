from __future__ import annotations

from datetime import date, datetime, timezone

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.statistics import DailyStatistics
from app.models.user import User


class UserRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get(self, user_id: int) -> User | None:
        return await self.session.get(User, user_id)

    async def upsert_active(self, user_id: int, username: str | None, full_name: str | None) -> tuple[User, bool]:
        """Create the user if missing (returns is_new=True) and touch last_active_at."""
        user = await self.get(user_id)
        is_new = False
        if user is None:
            user = User(id=user_id, username=username, full_name=full_name)
            self.session.add(user)
            is_new = True
            await self._bump_stat("new_users_count")
        else:
            user.username = username
            user.full_name = full_name
            user.last_active_at = datetime.now(timezone.utc)
        await self.session.flush()
        return user, is_new

    async def _bump_stat(self, column: str) -> None:
        today = date.today()
        stat = await self.session.get(DailyStatistics, today)
        if stat is None:
            stat = DailyStatistics(day=today)
            self.session.add(stat)
            await self.session.flush()
        setattr(stat, column, getattr(stat, column) + 1)

    async def bump_search_stat(self) -> None:
        await self._bump_stat("searches_count")

    async def bump_movie_request_stat(self) -> None:
        await self._bump_stat("movie_requests_count")

    async def set_banned(self, user_id: int, banned: bool) -> bool:
        user = await self.get(user_id)
        if user is None:
            return False
        user.is_banned = banned
        await self.session.flush()
        return True

    async def count_total(self) -> int:
        result = await self.session.execute(select(func.count()).select_from(User))
        return result.scalar_one()

    async def count_active_since(self, since: datetime) -> int:
        result = await self.session.execute(
            select(func.count()).select_from(User).where(User.last_active_at >= since)
        )
        return result.scalar_one()

    async def today_new_users(self) -> int:
        stat = await self.session.get(DailyStatistics, date.today())
        return stat.new_users_count if stat else 0

    async def today_searches(self) -> int:
        stat = await self.session.get(DailyStatistics, date.today())
        return stat.searches_count if stat else 0

    async def all_active_user_ids(self):
        result = await self.session.execute(select(User.id).where(User.is_banned.is_(False)))
        return [row[0] for row in result.all()]

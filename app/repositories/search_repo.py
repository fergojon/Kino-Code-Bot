from __future__ import annotations

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.search_log import SearchLog


class SearchRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def log(self, *, user_id: int, query: str, results_count: int) -> None:
        self.session.add(SearchLog(user_id=user_id, query=query.strip(), results_count=results_count))
        await self.session.flush()

    async def count_total(self) -> int:
        result = await self.session.execute(select(func.count()).select_from(SearchLog))
        return result.scalar_one()

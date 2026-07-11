from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.broadcast_log import BroadcastLog


class BroadcastRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def create(self, *, admin_id: int, content_type: str, total_count: int) -> BroadcastLog:
        log = BroadcastLog(admin_id=admin_id, content_type=content_type, total_count=total_count)
        self.session.add(log)
        await self.session.flush()
        return log

    async def update_progress(self, log: BroadcastLog, sent: int, failed: int) -> None:
        log.sent_count = sent
        log.failed_count = failed
        await self.session.flush()

    async def list_recent(self, limit: int = 5) -> list[BroadcastLog]:
        result = await self.session.execute(select(BroadcastLog).order_by(BroadcastLog.created_at.desc()).limit(limit))
        return list(result.scalars().all())

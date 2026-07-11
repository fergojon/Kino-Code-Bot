from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.required_channel import RequiredChannel


class ChannelRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def list_all(self) -> list[RequiredChannel]:
        result = await self.session.execute(select(RequiredChannel).order_by(RequiredChannel.added_at))
        return list(result.scalars().all())

    async def list_active(self) -> list[RequiredChannel]:
        result = await self.session.execute(
            select(RequiredChannel).where(RequiredChannel.is_active.is_(True)).order_by(RequiredChannel.added_at)
        )
        return list(result.scalars().all())

    async def get(self, channel_id_pk: int) -> RequiredChannel | None:
        return await self.session.get(RequiredChannel, channel_id_pk)

    async def get_by_channel_id(self, telegram_channel_id: int) -> RequiredChannel | None:
        result = await self.session.execute(
            select(RequiredChannel).where(RequiredChannel.channel_id == telegram_channel_id)
        )
        return result.scalar_one_or_none()

    async def create(
        self, *, channel_id: int, title: str, username: str | None, invite_link: str | None
    ) -> RequiredChannel:
        channel = RequiredChannel(channel_id=channel_id, title=title, username=username, invite_link=invite_link)
        self.session.add(channel)
        await self.session.flush()
        return channel

    async def delete(self, pk: int) -> bool:
        channel = await self.get(pk)
        if channel is None:
            return False
        await self.session.delete(channel)
        await self.session.flush()
        return True

    async def toggle_active(self, pk: int) -> RequiredChannel | None:
        channel = await self.get(pk)
        if channel is None:
            return None
        channel.is_active = not channel.is_active
        await self.session.flush()
        return channel

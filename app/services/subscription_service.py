"""Checks whether a user is subscribed to all currently-active required channels."""

from __future__ import annotations

from aiogram import Bot
from aiogram.exceptions import TelegramBadRequest

from app.models.required_channel import RequiredChannel

MEMBER_STATUSES = {"member", "administrator", "creator"}


class SubscriptionService:
    def __init__(self, bot: Bot) -> None:
        self.bot = bot

    async def is_subscribed_to(self, user_id: int, channel: RequiredChannel) -> bool:
        try:
            member = await self.bot.get_chat_member(chat_id=channel.channel_id, user_id=user_id)
        except TelegramBadRequest:
            # Bot is not an admin of the channel, or the channel is unreachable.
            # Fail open would be a security hole, so treat it as "not subscribed".
            return False
        return member.status in MEMBER_STATUSES

    async def get_unsubscribed_channels(
        self, user_id: int, channels: list[RequiredChannel]
    ) -> list[RequiredChannel]:
        missing: list[RequiredChannel] = []
        for channel in channels:
            if not await self.is_subscribed_to(user_id, channel):
                missing.append(channel)
        return missing

"""Gates user-facing handlers behind mandatory channel subscription."""

from __future__ import annotations

from typing import Any, Awaitable, Callable

from aiogram import BaseMiddleware, Bot
from aiogram.types import CallbackQuery, Message, TelegramObject
from sqlalchemy.ext.asyncio import AsyncSession

from app.keyboards.user_kb import subscription_kb
from app.repositories.channel_repo import ChannelRepository
from app.services.subscription_service import SubscriptionService

# Commands/callbacks that must always go through, even while unsubscribed.
ALLOWED_COMMANDS = {"/start"}
ALLOWED_CALLBACK_PREFIXES = ("sub:check",)


class SubscriptionMiddleware(BaseMiddleware):
    async def __call__(
        self,
        handler: Callable[[TelegramObject, dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: dict[str, Any],
    ) -> Any:
        if isinstance(event, Message) and event.text in ALLOWED_COMMANDS:
            return await handler(event, data)
        if isinstance(event, CallbackQuery) and event.data and event.data.startswith(ALLOWED_CALLBACK_PREFIXES):
            return await handler(event, data)

        session: AsyncSession = data["session"]
        bot: Bot = data["bot"]
        user = data.get("event_from_user")
        if user is None:
            return await handler(event, data)

        channels = await ChannelRepository(session).list_active()
        if channels:
            service = SubscriptionService(bot)
            missing = await service.get_unsubscribed_channels(user.id, channels)
            if missing:
                text = "Botdan foydalanish uchun quyidagi kanallarga obuna bo'ling."
                if isinstance(event, Message):
                    await event.answer(text, reply_markup=subscription_kb(missing))
                elif isinstance(event, CallbackQuery) and event.message:
                    await event.message.answer(text, reply_markup=subscription_kb(missing))
                    await event.answer()
                return None

        return await handler(event, data)

"""Upserts the acting user on every update and blocks banned users."""

from __future__ import annotations

from typing import Any, Awaitable, Callable

from aiogram import BaseMiddleware
from aiogram.types import TelegramObject
from sqlalchemy.ext.asyncio import AsyncSession

from app.repositories.user_repo import UserRepository


class UserActivityMiddleware(BaseMiddleware):
    async def __call__(
        self,
        handler: Callable[[TelegramObject, dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: dict[str, Any],
    ) -> Any:
        user = data.get("event_from_user")
        session: AsyncSession | None = data.get("session")
        if user is not None and session is not None and not user.is_bot:
            repo = UserRepository(session)
            db_user, _ = await repo.upsert_active(user.id, user.username, user.full_name)
            data["db_user"] = db_user
            if db_user.is_banned:
                return None
        return await handler(event, data)

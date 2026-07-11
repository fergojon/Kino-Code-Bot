from __future__ import annotations

from aiogram.filters import BaseFilter
from aiogram.types import TelegramObject

from app.config import get_settings


class IsAdmin(BaseFilter):
    """Passes only for user ids listed in the ADMIN_IDS environment variable."""

    async def __call__(self, event: TelegramObject, **kwargs) -> bool:
        user = kwargs.get("event_from_user")
        if user is None:
            return False
        return user.id in get_settings().admin_ids

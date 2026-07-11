"""Sends a broadcast message to every non-banned user with basic rate limiting."""

from __future__ import annotations

import asyncio
from dataclasses import dataclass

from aiogram import Bot
from aiogram.exceptions import TelegramForbiddenError, TelegramRetryAfter, TelegramBadRequest
from aiogram.types import InlineKeyboardMarkup

from app.repositories.broadcast_repo import BroadcastRepository
from app.repositories.user_repo import UserRepository


@dataclass
class BroadcastContent:
    kind: str  # "text" | "photo" | "video" | "forward"
    text: str | None = None
    file_id: str | None = None
    caption: str | None = None
    from_chat_id: int | None = None
    message_id: int | None = None
    reply_markup: InlineKeyboardMarkup | None = None


class BroadcastService:
    def __init__(
        self,
        bot: Bot,
        user_repo: UserRepository,
        broadcast_repo: BroadcastRepository,
        delay_seconds: float = 0.05,
    ) -> None:
        self.bot = bot
        self.user_repo = user_repo
        self.broadcast_repo = broadcast_repo
        self.delay_seconds = delay_seconds

    async def _send_one(self, chat_id: int, content: BroadcastContent) -> bool:
        try:
            if content.kind == "text":
                await self.bot.send_message(chat_id, content.text or "", reply_markup=content.reply_markup)
            elif content.kind == "photo":
                await self.bot.send_photo(
                    chat_id, content.file_id, caption=content.caption, reply_markup=content.reply_markup
                )
            elif content.kind == "video":
                await self.bot.send_video(
                    chat_id, content.file_id, caption=content.caption, reply_markup=content.reply_markup
                )
            elif content.kind == "forward":
                await self.bot.copy_message(
                    chat_id=chat_id,
                    from_chat_id=content.from_chat_id,
                    message_id=content.message_id,
                    reply_markup=content.reply_markup,
                )
            else:
                return False
            return True
        except TelegramRetryAfter as exc:
            await asyncio.sleep(exc.retry_after)
            return await self._send_one(chat_id, content)
        except (TelegramForbiddenError, TelegramBadRequest):
            return False

    async def run(self, admin_id: int, content: BroadcastContent) -> tuple[int, int, int]:
        user_ids = await self.user_repo.all_active_user_ids()
        total = len(user_ids)
        log = await self.broadcast_repo.create(admin_id=admin_id, content_type=content.kind, total_count=total)

        sent = 0
        failed = 0
        for idx, user_id in enumerate(user_ids):
            ok = await self._send_one(user_id, content)
            if ok:
                sent += 1
            else:
                failed += 1
            if idx % 25 == 0:
                await self.broadcast_repo.update_progress(log, sent, failed)
            await asyncio.sleep(self.delay_seconds)

        await self.broadcast_repo.update_progress(log, sent, failed)
        return total, sent, failed

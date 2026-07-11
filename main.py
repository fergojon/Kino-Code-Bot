"""KinoCodeBot entrypoint: builds the Dispatcher, registers middlewares/routers, starts polling."""

from __future__ import annotations

import asyncio
import logging

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.fsm.storage.memory import MemoryStorage

from app.config import get_settings
from app.database.engine import get_engine, get_session_maker
from app.handlers.admin import admin_router
from app.handlers.user import user_router
from app.middlewares.db_session import DbSessionMiddleware
from app.middlewares.error_logging import ErrorLoggingMiddleware
from app.middlewares.throttling import ThrottlingMiddleware
from app.middlewares.user_activity import UserActivityMiddleware
from app.utils.logger import setup_logging

logger = logging.getLogger("bot.main")


async def main() -> None:
    settings = get_settings()
    setup_logging(settings.log_level)

    bot = Bot(token=settings.bot_token, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
    dp = Dispatcher(storage=MemoryStorage())

    session_maker = get_session_maker()

    # Order matters: db session must be available before user-activity/subscription
    # middlewares run, and error logging should wrap everything else.
    dp.update.outer_middleware(ErrorLoggingMiddleware())
    dp.update.outer_middleware(DbSessionMiddleware(session_maker))
    dp.message.middleware(ThrottlingMiddleware(settings.flood_limit_seconds))
    dp.message.middleware(UserActivityMiddleware())
    dp.callback_query.middleware(UserActivityMiddleware())

    # Admin router first so admin-only reply-keyboard labels are not shadowed
    # by any accidental user-router text match.
    dp.include_router(admin_router)
    dp.include_router(user_router)

    await bot.delete_webhook(drop_pending_updates=True)
    logger.info("KinoCodeBot ishga tushdi (polling rejimida).")

    try:
        await dp.start_polling(bot)
    finally:
        await get_engine().dispose()
        await bot.session.close()


if __name__ == "__main__":
    asyncio.run(main())

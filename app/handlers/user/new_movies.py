from __future__ import annotations

from aiogram import F, Router
from aiogram.types import CallbackQuery, Message
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import get_settings
from app.keyboards.user_kb import movie_list_kb
from app.repositories.movie_repo import MovieRepository

router = Router(name="new_movies")


@router.message(F.text == "🆕 Yangi kinolar")
async def show_new_movies(message: Message, session: AsyncSession) -> None:
    settings = get_settings()
    movies, total = await MovieRepository(session).list_new(0, settings.page_size)
    if not movies:
        await message.answer("Hozircha kinolar qo'shilmagan.")
        return
    await message.answer("🆕 Yangi qo'shilgan kinolar:", reply_markup=movie_list_kb(movies, "new", 0, total, settings.page_size))


@router.callback_query(F.data.startswith("pg:new:"))
async def paginate_new(callback: CallbackQuery, session: AsyncSession) -> None:
    settings = get_settings()
    page = int(callback.data.split(":")[2])
    movies, total = await MovieRepository(session).list_new(page, settings.page_size)
    kb = movie_list_kb(movies, "new", page, total, settings.page_size)
    try:
        await callback.message.edit_text("🆕 Yangi qo'shilgan kinolar:", reply_markup=kb)
    except Exception:
        await callback.message.answer("🆕 Yangi qo'shilgan kinolar:", reply_markup=kb)
    await callback.answer()

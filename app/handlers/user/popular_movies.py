from __future__ import annotations

from aiogram import F, Router
from aiogram.types import CallbackQuery, Message
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import get_settings
from app.keyboards.user_kb import movie_list_kb
from app.repositories.movie_repo import MovieRepository

router = Router(name="popular_movies")


@router.message(F.text == "🔥 Mashhur kinolar")
async def show_popular_movies(message: Message, session: AsyncSession) -> None:
    settings = get_settings()
    movies, total = await MovieRepository(session).list_popular(0, settings.page_size)
    if not movies:
        await message.answer("Hozircha kinolar qo'shilmagan.")
        return
    await message.answer("🔥 Eng mashhur kinolar:", reply_markup=movie_list_kb(movies, "popular", 0, total, settings.page_size))


@router.callback_query(F.data.startswith("pg:popular:"))
async def paginate_popular(callback: CallbackQuery, session: AsyncSession) -> None:
    settings = get_settings()
    page = int(callback.data.split(":")[2])
    movies, total = await MovieRepository(session).list_popular(page, settings.page_size)
    kb = movie_list_kb(movies, "popular", page, total, settings.page_size)
    try:
        await callback.message.edit_text("🔥 Eng mashhur kinolar:", reply_markup=kb)
    except Exception:
        await callback.message.answer("🔥 Eng mashhur kinolar:", reply_markup=kb)
    await callback.answer()

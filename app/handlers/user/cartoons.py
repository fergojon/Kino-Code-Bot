from __future__ import annotations

from aiogram import F, Router
from aiogram.types import CallbackQuery, Message
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import get_settings
from app.keyboards.user_kb import movie_list_kb
from app.models.movie import ContentType
from app.repositories.movie_repo import MovieRepository

router = Router(name="cartoons")


@router.message(F.text == "🎞 Multfilmlar")
async def show_cartoons(message: Message, session: AsyncSession) -> None:
    settings = get_settings()
    movies, total = await MovieRepository(session).list_by_type(ContentType.CARTOON, 0, settings.page_size)
    if not movies:
        await message.answer("Hozircha multfilmlar mavjud emas.")
        return
    await message.answer("🎞 Multfilmlar ro'yxati:", reply_markup=movie_list_kb(movies, "cartoons", 0, total, settings.page_size))


@router.callback_query(F.data.startswith("pg:cartoons:"))
async def paginate_cartoons(callback: CallbackQuery, session: AsyncSession) -> None:
    settings = get_settings()
    page = int(callback.data.split(":")[2])
    movies, total = await MovieRepository(session).list_by_type(ContentType.CARTOON, page, settings.page_size)
    kb = movie_list_kb(movies, "cartoons", page, total, settings.page_size)
    try:
        await callback.message.edit_text("🎞 Multfilmlar ro'yxati:", reply_markup=kb)
    except Exception:
        await callback.message.answer("🎞 Multfilmlar ro'yxati:", reply_markup=kb)
    await callback.answer()

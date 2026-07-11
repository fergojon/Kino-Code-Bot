from __future__ import annotations

from aiogram import F, Router
from aiogram.types import CallbackQuery, Message
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import get_settings
from app.keyboards.user_kb import genres_kb, movie_list_kb
from app.repositories.category_repo import CategoryRepository
from app.repositories.favorite_repo import FavoriteRepository
from app.repositories.movie_repo import MovieRepository
from app.utils.text_utils import format_movie_card
from app.keyboards.user_kb import movie_card_kb

router = Router(name="genres")


@router.message(F.text == "🎭 Janrlar")
async def show_genres(message: Message, session: AsyncSession) -> None:
    categories = await CategoryRepository(session).list_all()
    if not categories:
        await message.answer("Hozircha janrlar qo'shilmagan.")
        return
    await message.answer("🎭 Janrni tanlang:", reply_markup=genres_kb(categories))


@router.callback_query(F.data.startswith("genre:open:"))
async def open_genre(callback: CallbackQuery, session: AsyncSession) -> None:
    category_id = int(callback.data.split(":")[-1])
    await _render_genre_page(callback, session, category_id, page=0)


@router.callback_query(F.data.startswith("pg:genre:"))
async def paginate_genre(callback: CallbackQuery, session: AsyncSession) -> None:
    _, _, page_str, category_id_str = callback.data.split(":")
    await _render_genre_page(callback, session, int(category_id_str), page=int(page_str))


async def _render_genre_page(callback: CallbackQuery, session: AsyncSession, category_id: int, page: int) -> None:
    settings = get_settings()
    category = await CategoryRepository(session).get(category_id)
    if category is None:
        await callback.answer("Janr topilmadi.", show_alert=True)
        return
    movies, total = await MovieRepository(session).list_by_category(category_id, page, settings.page_size)
    if not movies:
        await callback.answer("Bu janrda hozircha kino yo'q.", show_alert=True)
        return
    kb = movie_list_kb(movies, "genre", page, total, settings.page_size, extra=str(category_id))
    text = f"🎭 <b>{category.name}</b> janridagi kinolar:"
    if callback.message.text == text or callback.message.caption:
        await callback.message.answer(text, reply_markup=kb)
    else:
        try:
            await callback.message.edit_text(text, reply_markup=kb)
        except Exception:
            await callback.message.answer(text, reply_markup=kb)
    await callback.answer()


@router.callback_query(F.data.startswith("movie:open:"))
async def open_movie(callback: CallbackQuery, session: AsyncSession) -> None:
    movie_id = int(callback.data.split(":")[-1])
    movie = await MovieRepository(session).get(movie_id)
    if movie is None:
        await callback.answer("Kino topilmadi.", show_alert=True)
        return
    is_favorite = await FavoriteRepository(session).is_favorite(callback.from_user.id, movie.id)
    await callback.message.answer(format_movie_card(movie), reply_markup=movie_card_kb(movie, is_favorite))
    await callback.answer()

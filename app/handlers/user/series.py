from __future__ import annotations

from aiogram import F, Router
from aiogram.types import CallbackQuery, Message
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import get_settings
from app.keyboards.user_kb import episodes_kb, movie_list_kb, seasons_kb
from app.models.movie import ContentType
from app.repositories.episode_repo import EpisodeRepository
from app.repositories.movie_repo import MovieRepository

router = Router(name="series")


@router.message(F.text == "📺 Seriallar")
async def show_series_list(message: Message, session: AsyncSession) -> None:
    await _render_series_page(message, session, page=0)


@router.callback_query(F.data.startswith("series:list:"))
async def paginate_series(callback: CallbackQuery, session: AsyncSession) -> None:
    page = int(callback.data.split(":")[-1])
    await _render_series_page(callback.message, session, page=page, edit=True, callback=callback)


@router.callback_query(F.data.startswith("pg:series:"))
async def paginate_series_pg(callback: CallbackQuery, session: AsyncSession) -> None:
    page = int(callback.data.split(":")[2])
    await _render_series_page(callback.message, session, page=page, edit=True, callback=callback)


async def _render_series_page(message: Message, session: AsyncSession, page: int, edit: bool = False, callback=None) -> None:
    settings = get_settings()
    movies, total = await MovieRepository(session).list_by_type(ContentType.SERIES, page, settings.page_size)
    if not movies:
        text = "Hozircha seriallar mavjud emas."
        if callback:
            await callback.answer(text, show_alert=True)
        else:
            await message.answer(text)
        return
    kb = movie_list_kb(movies, "series", page, total, settings.page_size)
    text = "📺 Seriallar ro'yxati:"
    if edit:
        try:
            await message.edit_text(text, reply_markup=kb)
        except Exception:
            await message.answer(text, reply_markup=kb)
        if callback:
            await callback.answer()
    else:
        await message.answer(text, reply_markup=kb)


@router.callback_query(F.data.startswith("series:open:"))
async def open_series(callback: CallbackQuery, session: AsyncSession) -> None:
    movie_id = int(callback.data.split(":")[-1])
    movie = await MovieRepository(session).get(movie_id)
    if movie is None:
        await callback.answer("Serial topilmadi.", show_alert=True)
        return
    seasons = await EpisodeRepository(session).list_seasons(movie_id)
    if not seasons:
        await callback.answer("Bu serial uchun hali qismlar qo'shilmagan.", show_alert=True)
        return
    await callback.message.answer(f"📺 <b>{movie.title}</b>\n\nFaslni tanlang:", reply_markup=seasons_kb(movie_id, seasons))
    await callback.answer()


@router.callback_query(F.data.startswith("series:season:"))
async def open_season(callback: CallbackQuery, session: AsyncSession) -> None:
    _, _, movie_id_str, season_str = callback.data.split(":")
    movie_id, season = int(movie_id_str), int(season_str)
    episodes = await EpisodeRepository(session).list_by_season(movie_id, season)
    if not episodes:
        await callback.answer("Bu faslda qismlar topilmadi.", show_alert=True)
        return
    await callback.message.answer(f"📁 {season}-fasl qismlari:", reply_markup=episodes_kb(movie_id, season, episodes))
    await callback.answer()

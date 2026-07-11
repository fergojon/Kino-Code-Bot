from __future__ import annotations

from aiogram import F, Router
from aiogram.types import CallbackQuery, Message
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import get_settings
from app.keyboards.user_kb import movie_card_kb
from app.repositories.episode_repo import EpisodeRepository
from app.repositories.favorite_repo import FavoriteRepository
from app.repositories.movie_repo import MovieRepository
from app.services.movie_service import MovieDeliveryError, MovieService
from app.utils.text_utils import format_movie_card
from app.utils.validators import is_valid_code

router = Router(name="movie_code")

NOT_FOUND_TEXT = "❌ Bunday kodli kino topilmadi."


@router.message(F.text == "🎬 Kino kodi")
async def ask_for_code(message: Message) -> None:
    await message.answer("🔢 Kino kodini kiriting. Masalan: <code>1025</code>")


async def _send_movie_by_code(message: Message, session: AsyncSession, code: str) -> bool:
    movie_repo = MovieRepository(session)
    movie = await movie_repo.get_by_code(code)
    if movie is None:
        return False

    fav_repo = FavoriteRepository(session)
    is_favorite = await fav_repo.is_favorite(message.from_user.id, movie.id)
    await message.answer(format_movie_card(movie), reply_markup=movie_card_kb(movie, is_favorite))

    if movie.content_type.value != "series":
        service = MovieService(message.bot, movie_repo, EpisodeRepository(session))
        try:
            await service.deliver_movie(message.chat.id, movie)
        except MovieDeliveryError:
            await message.answer("⚠️ Kinoni yuborishda xatolik yuz berdi. Iltimos, admin bilan bog'laning.")
    return True


@router.message(F.text.regexp(r"^[A-Za-z0-9_\-]{1,32}$") & ~F.text.startswith("/"))
async def receive_possible_code(message: Message, session: AsyncSession) -> None:
    """Any short alphanumeric text is treated as a potential movie/episode code."""
    code = message.text.strip()
    if not is_valid_code(code):
        return

    episode_repo = EpisodeRepository(session)
    episode = await episode_repo.get_by_code(code)
    if episode is not None:
        movie_repo = MovieRepository(session)
        service = MovieService(message.bot, movie_repo, episode_repo)
        try:
            await service.deliver_episode(message.chat.id, episode)
        except MovieDeliveryError:
            await message.answer("⚠️ Qismni yuborishda xatolik yuz berdi. Iltimos, admin bilan bog'laning.")
        return

    found = await _send_movie_by_code(message, session, code)
    if not found:
        await message.answer(NOT_FOUND_TEXT)


@router.callback_query(F.data.startswith("movie:send:"))
async def send_movie_callback(callback: CallbackQuery, session: AsyncSession) -> None:
    movie_id = int(callback.data.split(":")[-1])
    movie_repo = MovieRepository(session)
    movie = await movie_repo.get(movie_id)
    if movie is None:
        await callback.answer(NOT_FOUND_TEXT, show_alert=True)
        return
    service = MovieService(callback.bot, movie_repo, EpisodeRepository(session))
    try:
        await service.deliver_movie(callback.message.chat.id, movie)
        await callback.answer()
    except MovieDeliveryError:
        await callback.answer("⚠️ Yuborishda xatolik yuz berdi.", show_alert=True)


@router.callback_query(F.data.startswith("episode:send:"))
async def send_episode_callback(callback: CallbackQuery, session: AsyncSession) -> None:
    episode_id = int(callback.data.split(":")[-1])
    episode_repo = EpisodeRepository(session)
    episode = await episode_repo.get(episode_id)
    if episode is None:
        await callback.answer(NOT_FOUND_TEXT, show_alert=True)
        return
    movie_repo = MovieRepository(session)
    service = MovieService(callback.bot, movie_repo, episode_repo)
    try:
        await service.deliver_episode(callback.message.chat.id, episode)
        await callback.answer()
    except MovieDeliveryError:
        await callback.answer("⚠️ Yuborishda xatolik yuz berdi.", show_alert=True)

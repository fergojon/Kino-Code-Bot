"""Admin flow for adding episodes to a series."""

from __future__ import annotations

from aiogram import F, Router
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import get_settings
from app.repositories.episode_repo import EpisodeRepository
from app.repositories.movie_repo import MovieRepository
from app.states.admin_states import AddEpisodeStates
from app.utils.validators import is_valid_code, parse_positive_int

router = Router(name="admin_episodes")


@router.callback_query(F.data.startswith("adm:episode:add:"))
async def start_add_episode(callback: CallbackQuery, state: FSMContext) -> None:
    movie_id = int(callback.data.split(":")[-1])
    await state.update_data(episode_movie_id=movie_id)
    await state.set_state(AddEpisodeStates.waiting_season)
    await callback.message.answer("📁 Fasl raqamini kiriting. Masalan: <code>1</code>")
    await callback.answer()


@router.message(AddEpisodeStates.waiting_season)
async def receive_season(message: Message, state: FSMContext) -> None:
    season = parse_positive_int(message.text or "")
    if season is None:
        await message.answer("❌ Noto'g'ri raqam. Qaytadan kiriting.")
        return
    await state.update_data(episode_season=season)
    await state.set_state(AddEpisodeStates.waiting_episode_number)
    await message.answer("🔢 Qism raqamini kiriting. Masalan: <code>1</code>")


@router.message(AddEpisodeStates.waiting_episode_number)
async def receive_episode_number(message: Message, state: FSMContext) -> None:
    number = parse_positive_int(message.text or "")
    if number is None:
        await message.answer("❌ Noto'g'ri raqam. Qaytadan kiriting.")
        return
    await state.update_data(episode_number=number)
    await state.set_state(AddEpisodeStates.waiting_code)
    await message.answer("🔢 Ushbu qism uchun kod kiriting.")


@router.message(AddEpisodeStates.waiting_code)
async def receive_episode_code(message: Message, state: FSMContext, session: AsyncSession) -> None:
    code = (message.text or "").strip()
    if not is_valid_code(code):
        await message.answer("❌ Noto'g'ri kod format.")
        return
    if await EpisodeRepository(session).code_exists(code) or await MovieRepository(session).code_exists(code):
        await message.answer("⚠️ Bu kod band. Boshqa kod kiriting.")
        return
    await state.update_data(episode_code=code)
    await state.set_state(AddEpisodeStates.waiting_video)
    await message.answer("🎬 Ushbu qism videosini yuboring.")


@router.message(AddEpisodeStates.waiting_video, F.video)
async def receive_episode_video(message: Message, state: FSMContext, session: AsyncSession) -> None:
    settings = get_settings()
    forwarded = await message.bot.copy_message(
        chat_id=settings.storage_channel_id, from_chat_id=message.chat.id, message_id=message.message_id
    )
    data = await state.get_data()
    episode = await EpisodeRepository(session).create(
        movie_id=data["episode_movie_id"],
        season_number=data["episode_season"],
        episode_number=data["episode_number"],
        code=data["episode_code"],
        channel_id=settings.storage_channel_id,
        channel_message_id=forwarded.message_id,
    )
    await state.clear()
    await message.answer(
        f"✅ {episode.season_number}-fasl {episode.episode_number}-qism qo'shildi. Kod: <code>{episode.code}</code>"
    )


@router.message(AddEpisodeStates.waiting_video)
async def receive_episode_video_invalid(message: Message) -> None:
    await message.answer("❌ Iltimos, video fayl yuboring.")

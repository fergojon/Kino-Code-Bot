from __future__ import annotations

from aiogram import F, Router
from aiogram.types import CallbackQuery, Message
from sqlalchemy.ext.asyncio import AsyncSession

from app.keyboards.user_kb import favorites_kb
from app.repositories.favorite_repo import FavoriteRepository

router = Router(name="favorites")


@router.message(F.text == "❤️ Sevimlilar")
async def show_favorites(message: Message, session: AsyncSession) -> None:
    favorites = await FavoriteRepository(session).list_for_user(message.from_user.id)
    if not favorites:
        await message.answer("📄 Sevimlilar ro'yxati bo'sh. Kino kartasidagi ❤️ tugmasi orqali qo'shishingiz mumkin.")
        return
    await message.answer("❤️ Sevimlilar ro'yxati:", reply_markup=favorites_kb(favorites))


@router.callback_query(F.data.startswith("movie:fav_add:"))
async def add_favorite(callback: CallbackQuery, session: AsyncSession) -> None:
    movie_id = int(callback.data.split(":")[-1])
    added = await FavoriteRepository(session).add(callback.from_user.id, movie_id)
    await callback.answer("❤️ Sevimlilarga qo'shildi." if added else "Bu kino allaqachon sevimlilarda.")


@router.callback_query(F.data.startswith("movie:fav_del:"))
async def remove_favorite(callback: CallbackQuery, session: AsyncSession) -> None:
    movie_id = int(callback.data.split(":")[-1])
    removed = await FavoriteRepository(session).remove(callback.from_user.id, movie_id)
    await callback.answer("🗑 Sevimlilardan o'chirildi." if removed else "Bu kino sevimlilarda topilmadi.")

from __future__ import annotations

from aiogram import F, Router
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message
from sqlalchemy.ext.asyncio import AsyncSession

from app.keyboards.admin_kb import genres_management_kb
from app.repositories.category_repo import CategoryRepository
from app.states.admin_states import AddGenreStates

router = Router(name="admin_genres")


async def _render_genres(session: AsyncSession):
    categories = await CategoryRepository(session).list_all()
    text = "📂 Janrlar ro'yxati:" if categories else "📂 Hozircha janrlar qo'shilmagan."
    return text, genres_management_kb(categories)


@router.message(F.text == "📂 Janrlar")
async def show_genres_admin(message: Message, session: AsyncSession) -> None:
    text, kb = await _render_genres(session)
    await message.answer(text, reply_markup=kb)


@router.callback_query(F.data == "adm:genre:add")
async def ask_genre_name(callback: CallbackQuery, state: FSMContext) -> None:
    await state.set_state(AddGenreStates.waiting_name)
    await callback.message.answer("✍️ Yangi janr nomini kiriting. Masalan: <code>Jangari</code>")
    await callback.answer()


@router.message(AddGenreStates.waiting_name)
async def save_genre_name(message: Message, state: FSMContext, session: AsyncSession) -> None:
    await state.clear()
    name = message.text.strip()
    repo = CategoryRepository(session)
    if await repo.get_by_name(name):
        await message.answer("⚠️ Bu janr allaqachon mavjud.")
        return
    await repo.create(name)
    text, kb = await _render_genres(session)
    await message.answer(f"✅ \"{name}\" janri qo'shildi.\n\n{text}", reply_markup=kb)


@router.callback_query(F.data.startswith("adm:genre:del:"))
async def delete_genre(callback: CallbackQuery, session: AsyncSession) -> None:
    category_id = int(callback.data.split(":")[-1])
    await CategoryRepository(session).delete(category_id)
    text, kb = await _render_genres(session)
    await callback.message.edit_text(text, reply_markup=kb)
    await callback.answer("🗑 O'chirildi.")

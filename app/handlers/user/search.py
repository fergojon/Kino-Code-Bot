from __future__ import annotations

from aiogram import F, Router
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import Message
from sqlalchemy.ext.asyncio import AsyncSession

from app.keyboards.user_kb import search_results_kb
from app.repositories.movie_repo import MovieRepository
from app.repositories.search_repo import SearchRepository
from app.repositories.user_repo import UserRepository

router = Router(name="search")


class SearchStates(StatesGroup):
    waiting_query = State()


@router.message(F.text == "🔍 Kino qidirish")
async def ask_query(message: Message, state: FSMContext) -> None:
    await state.set_state(SearchStates.waiting_query)
    await message.answer("🔍 Qidirmoqchi bo'lgan kino nomini yozing. Masalan: <code>avatar</code>")


@router.message(SearchStates.waiting_query)
async def perform_search(message: Message, state: FSMContext, session: AsyncSession) -> None:
    await state.clear()
    query = message.text.strip()
    if not query:
        await message.answer("Qidiruv so'zini kiriting.")
        return

    movies = await MovieRepository(session).search_by_title(query)
    await SearchRepository(session).log(user_id=message.from_user.id, query=query, results_count=len(movies))
    await UserRepository(session).bump_search_stat()

    if not movies:
        await message.answer(f"❌ \"{query}\" bo'yicha hech narsa topilmadi.")
        return

    await message.answer(f"🔍 \"{query}\" bo'yicha natijalar:", reply_markup=search_results_kb(movies))

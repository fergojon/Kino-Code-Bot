from __future__ import annotations

from aiogram import F, Router
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message
from sqlalchemy.ext.asyncio import AsyncSession

from app.keyboards.admin_kb import user_actions_kb
from app.repositories.user_repo import UserRepository
from app.states.admin_states import UserSearchStates

router = Router(name="admin_users")


@router.message(F.text == "👥 Foydalanuvchilar")
async def ask_user_id(message: Message, state: FSMContext) -> None:
    await state.set_state(UserSearchStates.waiting_user_id)
    await message.answer("🆔 Foydalanuvchi ID raqamini yuboring.")


@router.message(UserSearchStates.waiting_user_id)
async def show_user_info(message: Message, state: FSMContext, session: AsyncSession) -> None:
    await state.clear()
    if not message.text.strip().isdigit():
        await message.answer("❌ Noto'g'ri ID format.")
        return
    user_id = int(message.text.strip())
    user = await UserRepository(session).get(user_id)
    if user is None:
        await message.answer("❌ Bu ID bo'yicha foydalanuvchi topilmadi.")
        return

    status = "⛔ Bloklangan" if user.is_banned else "✅ Faol"
    text = (
        f"👤 <b>{user.full_name or '—'}</b>\n"
        f"🆔 <code>{user.id}</code>\n"
        f"📛 @{user.username or '—'}\n"
        f"📅 Qo'shilgan: {user.joined_at:%Y-%m-%d}\n"
        f"🕓 Oxirgi faollik: {user.last_active_at:%Y-%m-%d %H:%M}\n"
        f"📌 Holati: {status}"
    )
    await message.answer(text, reply_markup=user_actions_kb(user.id, user.is_banned))


@router.callback_query(F.data.startswith("adm:user:ban:"))
async def ban_user(callback: CallbackQuery, session: AsyncSession) -> None:
    user_id = int(callback.data.split(":")[-1])
    await UserRepository(session).set_banned(user_id, True)
    await callback.message.edit_reply_markup(reply_markup=user_actions_kb(user_id, True))
    await callback.answer("⛔ Foydalanuvchi bloklandi.")


@router.callback_query(F.data.startswith("adm:user:unban:"))
async def unban_user(callback: CallbackQuery, session: AsyncSession) -> None:
    user_id = int(callback.data.split(":")[-1])
    await UserRepository(session).set_banned(user_id, False)
    await callback.message.edit_reply_markup(reply_markup=user_actions_kb(user_id, False))
    await callback.answer("✅ Blok olib tashlandi.")

from __future__ import annotations

from aiogram import F, Router
from aiogram.fsm.context import FSMContext
from aiogram.types import Message

from app.config import get_settings
from app.states.admin_states import ContactAdminStates

router = Router(name="contact_admin")


@router.message(F.text == "📞 Admin bilan bog'lanish")
async def ask_message_for_admin(message: Message, state: FSMContext) -> None:
    await state.set_state(ContactAdminStates.waiting_message)
    await message.answer("✍️ Adminга yubormoqchi bo'lgan xabaringizni yozing.")


@router.message(ContactAdminStates.waiting_message)
async def forward_message_to_admins(message: Message, state: FSMContext) -> None:
    await state.clear()
    settings = get_settings()
    user = message.from_user
    header = f"📩 Foydalanuvchidan xabar:\n👤 {user.full_name} (@{user.username or '—'})\n🆔 <code>{user.id}</code>\n\n"
    for admin_id in settings.admin_ids:
        try:
            await message.bot.send_message(admin_id, header + message.text)
        except Exception:
            continue
    await message.answer("✅ Xabaringiz adminga yuborildi.")

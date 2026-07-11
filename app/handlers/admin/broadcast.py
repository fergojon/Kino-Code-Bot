"""Admin flow for composing and sending broadcasts to all users."""

from __future__ import annotations

from aiogram import F, Router
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, InlineKeyboardButton, InlineKeyboardMarkup, Message
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import get_settings
from app.keyboards.admin_kb import broadcast_button_choice_kb, broadcast_type_kb
from app.repositories.broadcast_repo import BroadcastRepository
from app.repositories.user_repo import UserRepository
from app.services.broadcast_service import BroadcastContent, BroadcastService
from app.states.admin_states import BroadcastStates

router = Router(name="admin_broadcast")

TYPE_LABELS = {"text": "📝 Matn", "photo": "🖼 Rasm", "video": "🎬 Video", "forward": "↪️ Forward xabar"}


@router.message(F.text == "📢 Reklama")
async def start_broadcast(message: Message, state: FSMContext) -> None:
    await state.clear()
    await state.set_state(BroadcastStates.waiting_content_type)
    await message.answer("📢 Reklama turini tanlang:", reply_markup=broadcast_type_kb())


@router.callback_query(BroadcastStates.waiting_content_type, F.data.startswith("adm:bc:"))
async def choose_broadcast_type(callback: CallbackQuery, state: FSMContext) -> None:
    kind = callback.data.split(":")[-1]
    if kind not in TYPE_LABELS:
        await callback.answer()
        return
    await state.update_data(bc_kind=kind, bc_buttons=[])
    await state.set_state(BroadcastStates.waiting_content)

    prompts = {
        "text": "📝 Matnni yuboring.",
        "photo": "🖼 Rasmni (caption bilan) yuboring.",
        "video": "🎬 Videoni (caption bilan) yuboring.",
        "forward": "↪️ Yubormoqchi bo'lgan xabarni forward qiling.",
    }
    await callback.message.answer(prompts[kind])
    await callback.answer()


@router.message(BroadcastStates.waiting_content)
async def receive_broadcast_content(message: Message, state: FSMContext) -> None:
    data = await state.get_data()
    kind = data.get("bc_kind")
    content: dict = {}

    if kind == "text":
        if not message.text:
            await message.answer("❌ Matn yuboring.")
            return
        content = {"text": message.text}
    elif kind == "photo":
        if not message.photo:
            await message.answer("❌ Rasm yuboring.")
            return
        content = {"file_id": message.photo[-1].file_id, "caption": message.caption}
    elif kind == "video":
        if not message.video:
            await message.answer("❌ Video yuboring.")
            return
        content = {"file_id": message.video.file_id, "caption": message.caption}
    elif kind == "forward":
        content = {"from_chat_id": message.chat.id, "message_id": message.message_id}
    else:
        await message.answer("❌ Nomalum xato. Qaytadan boshlang.")
        await state.clear()
        return

    await state.update_data(bc_content=content)
    await state.set_state(BroadcastStates.confirm)
    await message.answer(
        "✅ Kontent qabul qilindi. Inline tugma qo'shishni istaysizmi yoki to'g'ridan-to'g'ri yuboraysizmi?",
        reply_markup=broadcast_button_choice_kb(),
    )


@router.callback_query(BroadcastStates.confirm, F.data == "adm:bc:add_button")
async def ask_button_text(callback: CallbackQuery, state: FSMContext) -> None:
    await state.set_state(BroadcastStates.waiting_button_text)
    await callback.message.answer("✍️ Tugma matnini kiriting.")
    await callback.answer()


@router.message(BroadcastStates.waiting_button_text)
async def receive_button_text(message: Message, state: FSMContext) -> None:
    await state.update_data(bc_pending_button_text=message.text.strip())
    await state.set_state(BroadcastStates.waiting_button_url)
    await message.answer("🔗 Tugma uchun havolani (URL) kiriting.")


@router.message(BroadcastStates.waiting_button_url)
async def receive_button_url(message: Message, state: FSMContext) -> None:
    url = message.text.strip()
    if not (url.startswith("http://") or url.startswith("https://") or url.startswith("t.me")):
        await message.answer("❌ To'g'ri havola kiriting (https:// bilan boshlanishi kerak).")
        return
    data = await state.get_data()
    buttons = data.get("bc_buttons", [])
    buttons.append({"text": data.get("bc_pending_button_text", "Havola"), "url": url})
    await state.update_data(bc_buttons=buttons)
    await state.set_state(BroadcastStates.confirm)
    await message.answer(f"✅ Tugma qo'shildi ({len(buttons)} ta). Yana amal tanlang:", reply_markup=broadcast_button_choice_kb())


@router.callback_query(BroadcastStates.confirm, F.data == "adm:bc:confirm")
async def confirm_and_send(callback: CallbackQuery, state: FSMContext, session: AsyncSession) -> None:
    data = await state.get_data()
    kind = data.get("bc_kind")
    content_data = data.get("bc_content", {})
    buttons = data.get("bc_buttons", [])

    reply_markup = None
    if buttons:
        reply_markup = InlineKeyboardMarkup(
            inline_keyboard=[[InlineKeyboardButton(text=b["text"], url=b["url"])] for b in buttons]
        )

    content = BroadcastContent(
        kind=kind,
        text=content_data.get("text"),
        file_id=content_data.get("file_id"),
        caption=content_data.get("caption"),
        from_chat_id=content_data.get("from_chat_id"),
        message_id=content_data.get("message_id"),
        reply_markup=reply_markup,
    )

    await state.clear()
    await callback.message.answer("🚀 Reklama yuborilmoqda, iltimos kuting...")
    await callback.answer()

    settings = get_settings()
    service = BroadcastService(
        callback.bot, UserRepository(session), BroadcastRepository(session), settings.broadcast_delay_seconds
    )
    total, sent, failed = await service.run(callback.from_user.id, content)
    await callback.message.answer(
        f"✅ Yuborish yakunlandi.\n\n👥 Jami: {total}\n✅ Yuborildi: {sent}\n❌ Xatolik: {failed}"
    )


@router.callback_query(F.data == "adm:bc:cancel")
async def cancel_broadcast(callback: CallbackQuery, state: FSMContext) -> None:
    await state.clear()
    await callback.message.answer("❌ Reklama yuborish bekor qilindi.")
    await callback.answer()

from __future__ import annotations

from aiogram import F, Router
from aiogram.exceptions import TelegramBadRequest
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message
from sqlalchemy.ext.asyncio import AsyncSession

from app.keyboards.admin_kb import channels_management_kb
from app.repositories.channel_repo import ChannelRepository
from app.states.admin_states import AddChannelStates

router = Router(name="admin_channels")


async def _render_channels(session: AsyncSession):
    channels = await ChannelRepository(session).list_all()
    text = "📢 Majburiy kanallar ro'yxati:" if channels else "📢 Hozircha majburiy kanallar qo'shilmagan."
    return text, channels_management_kb(channels)


@router.message(F.text == "📢 Majburiy kanallar")
async def show_channels_admin(message: Message, session: AsyncSession) -> None:
    text, kb = await _render_channels(session)
    await message.answer(text, reply_markup=kb)


@router.callback_query(F.data == "adm:channel:add")
async def ask_channel_forward(callback: CallbackQuery, state: FSMContext) -> None:
    await state.set_state(AddChannelStates.waiting_forward)
    await callback.message.answer(
        "➕ Kanal qo'shish uchun quyidagilardan birini bajaring:\n\n"
        "1️⃣ Kanaldan istalgan xabarni botga forward qiling,\n"
        "2️⃣ Yoki kanalning username'ini (@kanal) yuboring.\n\n"
        "Eslatma: bot ushbu kanalda admin bo'lishi shart."
    )
    await callback.answer()


@router.message(AddChannelStates.waiting_forward)
async def save_channel(message: Message, state: FSMContext, session: AsyncSession) -> None:
    await state.clear()
    chat = None

    if message.forward_from_chat is not None:
        chat = message.forward_from_chat
    elif message.text:
        identifier = message.text.strip()
        try:
            chat = await message.bot.get_chat(identifier)
        except TelegramBadRequest:
            chat = None

    if chat is None:
        await message.answer("❌ Kanalni aniqlab bo'lmadi. Qaytadan urinib ko'ring.")
        return

    repo = ChannelRepository(session)
    if await repo.get_by_channel_id(chat.id):
        await message.answer("⚠️ Bu kanal allaqachon qo'shilgan.")
        return

    invite_link = None
    try:
        member = await message.bot.get_chat_member(chat.id, message.bot.id)
        if member.status not in ("administrator", "creator"):
            await message.answer("⚠️ Bot bu kanalda admin emas. Iltimos, botni admin qilib, qayta urinib ko'ring.")
            return
    except TelegramBadRequest:
        await message.answer("⚠️ Bot bu kanalga kira olmadi. Botni kanalga admin qilib qo'shing.")
        return

    if not chat.username:
        try:
            invite_link = await message.bot.export_chat_invite_link(chat.id)
        except TelegramBadRequest:
            invite_link = None

    await repo.create(channel_id=chat.id, title=chat.title or chat.username or str(chat.id), username=chat.username, invite_link=invite_link)
    text, kb = await _render_channels(session)
    await message.answer(f"✅ Kanal qo'shildi.\n\n{text}", reply_markup=kb)


@router.callback_query(F.data.startswith("adm:channel:toggle:"))
async def toggle_channel(callback: CallbackQuery, session: AsyncSession) -> None:
    pk = int(callback.data.split(":")[-1])
    await ChannelRepository(session).toggle_active(pk)
    text, kb = await _render_channels(session)
    await callback.message.edit_text(text, reply_markup=kb)
    await callback.answer("♻️ Holat o'zgartirildi.")


@router.callback_query(F.data.startswith("adm:channel:del:"))
async def delete_channel(callback: CallbackQuery, session: AsyncSession) -> None:
    pk = int(callback.data.split(":")[-1])
    await ChannelRepository(session).delete(pk)
    text, kb = await _render_channels(session)
    await callback.message.edit_text(text, reply_markup=kb)
    await callback.answer("🗑 O'chirildi.")

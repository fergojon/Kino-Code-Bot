from __future__ import annotations

from aiogram import F, Router
from aiogram.filters import CommandStart
from aiogram.types import CallbackQuery, Message
from sqlalchemy.ext.asyncio import AsyncSession

from app.keyboards.user_kb import main_menu_kb, subscription_kb
from app.repositories.channel_repo import ChannelRepository
from app.services.subscription_service import SubscriptionService

router = Router(name="start")

WELCOME_TEXT = (
    "🎬 <b>KinoCodeBot</b>ga xush kelibsiz!\n\n"
    "Bu bot orqali siz minglab kino, serial va multfilmlarni bemalol tomosha qilishingiz mumkin.\n\n"
    "Quyidagi menyudan kerakli bo'limni tanlang 👇"
)


@router.message(CommandStart())
async def cmd_start(message: Message, session: AsyncSession) -> None:
    channels = await ChannelRepository(session).list_active()
    if channels:
        service = SubscriptionService(message.bot)
        missing = await service.get_unsubscribed_channels(message.from_user.id, channels)
        if missing:
            await message.answer(
                "Botdan foydalanish uchun quyidagi kanallarga obuna bo'ling.",
                reply_markup=subscription_kb(missing),
            )
            return

    await message.answer(WELCOME_TEXT, reply_markup=main_menu_kb())


@router.callback_query(F.data == "sub:check")
async def check_subscription(callback: CallbackQuery, session: AsyncSession) -> None:
    channels = await ChannelRepository(session).list_active()
    service = SubscriptionService(callback.bot)
    missing = await service.get_unsubscribed_channels(callback.from_user.id, channels)
    if missing:
        await callback.answer("❌ Siz hali barcha kanallarga obuna bo'lmagansiz.", show_alert=True)
        return
    await callback.answer("✅ Obuna tasdiqlandi!")
    await callback.message.answer(WELCOME_TEXT, reply_markup=main_menu_kb())

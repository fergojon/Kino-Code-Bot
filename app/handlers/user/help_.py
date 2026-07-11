from __future__ import annotations

from aiogram import F, Router
from aiogram.types import Message

router = Router(name="help")

HELP_TEXT = (
    "ℹ️ <b>Yordam</b>\n\n"
    "🎬 <b>Kino kodi</b> — kino kodini yuborib, kerakli kinoni oling.\n"
    "🔍 <b>Kino qidirish</b> — kino nomi orqali qidiring.\n"
    "🎭 <b>Janrlar</b> — janrlar bo'yicha kinolarni ko'ring.\n"
    "📺 <b>Seriallar</b> — seriallarni fasl va qismlar bo'yicha ko'ring.\n"
    "🎞 <b>Multfilmlar</b> — multfilmlar ro'yxati.\n"
    "🆕 <b>Yangi kinolar</b> — so'nggi qo'shilgan kinolar.\n"
    "🔥 <b>Mashhur kinolar</b> — eng ko'p ko'rilgan kinolar.\n"
    "❤️ <b>Sevimlilar</b> — saqlangan kinolaringiz.\n"
    "📞 <b>Admin bilan bog'lanish</b> — admin bilan bevosita xabarlashing.\n"
)


@router.message(F.text == "ℹ️ Yordam")
async def show_help(message: Message) -> None:
    await message.answer(HELP_TEXT)

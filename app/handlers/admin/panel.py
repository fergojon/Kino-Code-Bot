from __future__ import annotations

from aiogram import F, Router
from aiogram.filters import Command
from aiogram.types import Message

from app.keyboards.admin_kb import admin_menu_kb
from app.keyboards.user_kb import main_menu_kb

router = Router(name="admin_panel")


@router.message(Command("admin"))
async def open_admin_panel(message: Message) -> None:
    await message.answer("🛠 Admin panelga xush kelibsiz.", reply_markup=admin_menu_kb())


@router.message(F.text == "🔙 Foydalanuvchi menyusi")
async def back_to_user_menu(message: Message) -> None:
    await message.answer("Asosiy menyu.", reply_markup=main_menu_kb())

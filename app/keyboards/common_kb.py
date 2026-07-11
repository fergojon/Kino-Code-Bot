from __future__ import annotations

from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup


def yes_no_kb(yes_callback: str, no_callback: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="✅ Ha", callback_data=yes_callback),
                InlineKeyboardButton(text="❌ Yo'q", callback_data=no_callback),
            ]
        ]
    )


def skip_kb(skip_callback: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text="⏭ O'tkazib yuborish", callback_data=skip_callback)]])

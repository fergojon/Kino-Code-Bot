from __future__ import annotations

from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup, KeyboardButton, ReplyKeyboardMarkup

from app.models.category import Category
from app.models.movie import Movie
from app.models.required_channel import RequiredChannel

ADMIN_MENU_BUTTONS = [
    ["🎬 Kinolar", "📺 Seriallar"],
    ["🎞 Multfilmlar", "📂 Janrlar"],
    ["📢 Reklama", "📊 Statistika"],
    ["👥 Foydalanuvchilar", "📢 Majburiy kanallar"],
    ["⚙️ Sozlamalar", "🔙 Foydalanuvchi menyusi"],
]


def admin_menu_kb() -> ReplyKeyboardMarkup:
    rows = [[KeyboardButton(text=label) for label in row] for row in ADMIN_MENU_BUTTONS]
    return ReplyKeyboardMarkup(keyboard=rows, resize_keyboard=True)


def content_type_choice_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="🎬 Kino", callback_data="adm:ct:movie")],
            [InlineKeyboardButton(text="📺 Serial", callback_data="adm:ct:series")],
            [InlineKeyboardButton(text="🎞 Multfilm", callback_data="adm:ct:cartoon")],
        ]
    )


def movies_management_kb(movies: list[Movie], page: int, total_pages: int) -> InlineKeyboardMarkup:
    rows = [
        [InlineKeyboardButton(text=f"{movie.title} ({movie.code})", callback_data=f"adm:movie:view:{movie.id}")]
        for movie in movies
    ]
    nav = []
    if page > 0:
        nav.append(InlineKeyboardButton(text="⬅️", callback_data=f"adm:movies:page:{page - 1}"))
    if total_pages > 1:
        nav.append(InlineKeyboardButton(text=f"{page + 1}/{total_pages}", callback_data="pg:noop"))
    if page < total_pages - 1:
        nav.append(InlineKeyboardButton(text="➡️", callback_data=f"adm:movies:page:{page + 1}"))
    if nav:
        rows.append(nav)
    rows.append([InlineKeyboardButton(text="➕ Kino qo'shish", callback_data="adm:movie:add")])
    return InlineKeyboardMarkup(inline_keyboard=rows)


def movie_detail_kb(movie: Movie) -> InlineKeyboardMarkup:
    rows = [
        [
            InlineKeyboardButton(text="✏️ Nomi", callback_data=f"adm:edit:{movie.id}:title"),
            InlineKeyboardButton(text="✏️ Yili", callback_data=f"adm:edit:{movie.id}:year"),
        ],
        [
            InlineKeyboardButton(text="✏️ Davlat", callback_data=f"adm:edit:{movie.id}:country"),
            InlineKeyboardButton(text="✏️ Davomiyligi", callback_data=f"adm:edit:{movie.id}:duration"),
        ],
        [
            InlineKeyboardButton(text="✏️ Til", callback_data=f"adm:edit:{movie.id}:language"),
            InlineKeyboardButton(text="✏️ Tavsif", callback_data=f"adm:edit:{movie.id}:description"),
        ],
        [InlineKeyboardButton(text="✏️ Poster", callback_data=f"adm:edit:{movie.id}:poster")],
    ]
    if movie.content_type.value == "series":
        rows.append([InlineKeyboardButton(text="➕ Qism qo'shish", callback_data=f"adm:episode:add:{movie.id}")])
    rows.append([InlineKeyboardButton(text="🗑 O'chirish", callback_data=f"adm:movie:delete:{movie.id}")])
    rows.append([InlineKeyboardButton(text="🔙 Ro'yxatga qaytish", callback_data="adm:movies:page:0")])
    return InlineKeyboardMarkup(inline_keyboard=rows)


def confirm_delete_kb(movie_id: int) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="✅ Ha, o'chirish", callback_data=f"adm:movie:delete_confirm:{movie_id}"),
                InlineKeyboardButton(text="❌ Bekor qilish", callback_data=f"adm:movie:view:{movie_id}"),
            ],
        ]
    )


def genres_management_kb(categories: list[Category]) -> InlineKeyboardMarkup:
    rows = [
        [
            InlineKeyboardButton(text=f"🎭 {category.name}", callback_data="pg:noop"),
            InlineKeyboardButton(text="🗑", callback_data=f"adm:genre:del:{category.id}"),
        ]
        for category in categories
    ]
    rows.append([InlineKeyboardButton(text="➕ Janr qo'shish", callback_data="adm:genre:add")])
    return InlineKeyboardMarkup(inline_keyboard=rows)


def genre_multiselect_kb(categories: list[Category], selected_ids: set[int]) -> InlineKeyboardMarkup:
    rows = []
    for category in categories:
        mark = "✅ " if category.id in selected_ids else ""
        rows.append(
            [InlineKeyboardButton(text=f"{mark}{category.name}", callback_data=f"adm:genre_sel:{category.id}")]
        )
    rows.append([InlineKeyboardButton(text="✅ Tayyor", callback_data="adm:genre_sel:done")])
    return InlineKeyboardMarkup(inline_keyboard=rows)


def channels_management_kb(channels: list[RequiredChannel]) -> InlineKeyboardMarkup:
    rows = []
    for channel in channels:
        status = "✅ Faol" if channel.is_active else "⛔ O'chirilgan"
        rows.append(
            [
                InlineKeyboardButton(text=f"{channel.title} ({status})", callback_data=f"adm:channel:toggle:{channel.id}"),
                InlineKeyboardButton(text="🗑", callback_data=f"adm:channel:del:{channel.id}"),
            ]
        )
    rows.append([InlineKeyboardButton(text="➕ Kanal qo'shish", callback_data="adm:channel:add")])
    return InlineKeyboardMarkup(inline_keyboard=rows)


def broadcast_type_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="📝 Matn", callback_data="adm:bc:text")],
            [InlineKeyboardButton(text="🖼 Rasm", callback_data="adm:bc:photo")],
            [InlineKeyboardButton(text="🎬 Video", callback_data="adm:bc:video")],
            [InlineKeyboardButton(text="↪️ Forward xabar", callback_data="adm:bc:forward")],
        ]
    )


def broadcast_button_choice_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="➕ Inline tugma qo'shish", callback_data="adm:bc:add_button")],
            [InlineKeyboardButton(text="✅ Yuborish", callback_data="adm:bc:confirm")],
            [InlineKeyboardButton(text="❌ Bekor qilish", callback_data="adm:bc:cancel")],
        ]
    )


def confirm_broadcast_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="✅ Yuborish", callback_data="adm:bc:send"),
                InlineKeyboardButton(text="❌ Bekor qilish", callback_data="adm:bc:cancel"),
            ]
        ]
    )


def user_actions_kb(user_id: int, is_banned: bool) -> InlineKeyboardMarkup:
    ban_button = (
        InlineKeyboardButton(text="✅ Unban qilish", callback_data=f"adm:user:unban:{user_id}")
        if is_banned
        else InlineKeyboardButton(text="⛔ Ban qilish", callback_data=f"adm:user:ban:{user_id}")
    )
    return InlineKeyboardMarkup(inline_keyboard=[[ban_button]])

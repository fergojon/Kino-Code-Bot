from __future__ import annotations

from aiogram.types import (
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    KeyboardButton,
    ReplyKeyboardMarkup,
)

from app.models.category import Category
from app.models.movie import Movie
from app.models.required_channel import RequiredChannel

MAIN_MENU_BUTTONS = [
    ["🎬 Kino kodi", "🔍 Kino qidirish"],
    ["🎭 Janrlar", "📺 Seriallar"],
    ["🎞 Multfilmlar", "🆕 Yangi kinolar"],
    ["🔥 Mashhur kinolar", "❤️ Sevimlilar"],
    ["📞 Admin bilan bog'lanish", "ℹ️ Yordam"],
]


def main_menu_kb() -> ReplyKeyboardMarkup:
    rows = [[KeyboardButton(text=label) for label in row] for row in MAIN_MENU_BUTTONS]
    return ReplyKeyboardMarkup(keyboard=rows, resize_keyboard=True)


def subscription_kb(channels: list[RequiredChannel]) -> InlineKeyboardMarkup:
    rows: list[list[InlineKeyboardButton]] = []
    for idx, channel in enumerate(channels, start=1):
        if channel.invite_link:
            url = channel.invite_link
        elif channel.username:
            url = f"https://t.me/{channel.username.lstrip('@')}"
        else:
            url = f"https://t.me/c/{str(channel.channel_id)[4:]}"
        rows.append([InlineKeyboardButton(text=f"📢 {idx}-kanal: {channel.title}", url=url)])
    rows.append([InlineKeyboardButton(text="✅ Tekshirish", callback_data="sub:check")])
    return InlineKeyboardMarkup(inline_keyboard=rows)


def cancel_kb() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text="⛔ Bekor qilish")]], resize_keyboard=True
    )


def genres_kb(categories: list[Category]) -> InlineKeyboardMarkup:
    rows = [
        [InlineKeyboardButton(text=f"🎭 {category.name}", callback_data=f"genre:open:{category.id}")]
        for category in categories
    ]
    return InlineKeyboardMarkup(inline_keyboard=rows)


def pagination_row(context: str, page: int, total_pages: int, extra: str = "") -> list[InlineKeyboardButton]:
    row: list[InlineKeyboardButton] = []
    if page > 0:
        row.append(InlineKeyboardButton(text="⬅️ Oldingi", callback_data=f"pg:{context}:{page - 1}:{extra}"))
    if total_pages > 1:
        row.append(InlineKeyboardButton(text=f"{page + 1}/{total_pages}", callback_data="pg:noop"))
    if page < total_pages - 1:
        row.append(InlineKeyboardButton(text="Keyingi ➡️", callback_data=f"pg:{context}:{page + 1}:{extra}"))
    return row


def movie_list_kb(
    movies: list[Movie], context: str, page: int, total: int, page_size: int, extra: str = ""
) -> InlineKeyboardMarkup:
    rows = [
        [InlineKeyboardButton(text=f"🎬 {movie.title}", callback_data=f"movie:open:{movie.id}")]
        for movie in movies
    ]
    total_pages = max(1, (total + page_size - 1) // page_size)
    nav = pagination_row(context, page, total_pages, extra)
    if nav:
        rows.append(nav)
    return InlineKeyboardMarkup(inline_keyboard=rows)


def movie_card_kb(movie: Movie, is_favorite: bool) -> InlineKeyboardMarkup:
    fav_button = (
        InlineKeyboardButton(text="💔 Sevimlilardan o'chirish", callback_data=f"movie:fav_del:{movie.id}")
        if is_favorite
        else InlineKeyboardButton(text="❤️ Sevimlilarga qo'shish", callback_data=f"movie:fav_add:{movie.id}")
    )
    rows = [[fav_button]]
    if movie.content_type.value == "series":
        rows.append([InlineKeyboardButton(text="📺 Fasllarni ko'rish", callback_data=f"series:open:{movie.id}")])
    else:
        rows.append([InlineKeyboardButton(text="▶️ Yuklab olish", callback_data=f"movie:send:{movie.id}")])
    return InlineKeyboardMarkup(inline_keyboard=rows)


def seasons_kb(movie_id: int, seasons: list[int]) -> InlineKeyboardMarkup:
    rows = [
        [InlineKeyboardButton(text=f"📁 {season}-fasl", callback_data=f"series:season:{movie_id}:{season}")]
        for season in seasons
    ]
    rows.append([InlineKeyboardButton(text="🔙 Orqaga", callback_data="series:list:0")])
    return InlineKeyboardMarkup(inline_keyboard=rows)


def episodes_kb(movie_id: int, season: int, episodes) -> InlineKeyboardMarkup:
    rows = [
        [InlineKeyboardButton(text=f"▶️ {episode.episode_number}-qism", callback_data=f"episode:send:{episode.id}")]
        for episode in episodes
    ]
    rows.append([InlineKeyboardButton(text="🔙 Fasllarga qaytish", callback_data=f"series:open:{movie_id}")])
    return InlineKeyboardMarkup(inline_keyboard=rows)


def search_results_kb(movies: list[Movie]) -> InlineKeyboardMarkup:
    rows = [
        [InlineKeyboardButton(text=f"🎬 {movie.title} ({movie.code})", callback_data=f"movie:open:{movie.id}")]
        for movie in movies
    ]
    return InlineKeyboardMarkup(inline_keyboard=rows)


def favorites_kb(favorites) -> InlineKeyboardMarkup:
    rows = []
    for favorite in favorites:
        rows.append(
            [
                InlineKeyboardButton(text=f"🎬 {favorite.movie.title}", callback_data=f"movie:open:{favorite.movie_id}"),
                InlineKeyboardButton(text="🗑", callback_data=f"movie:fav_del:{favorite.movie_id}"),
            ]
        )
    return InlineKeyboardMarkup(inline_keyboard=rows)

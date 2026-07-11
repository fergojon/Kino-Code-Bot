"""Rendering helpers that turn Movie/Episode ORM objects into chat-ready text."""

from __future__ import annotations

from app.models.movie import ContentType, Movie

CONTENT_TYPE_LABELS = {
    ContentType.MOVIE: "🎬 Kino",
    ContentType.SERIES: "📺 Serial",
    ContentType.CARTOON: "🎞 Multfilm",
}


def format_movie_card(movie: Movie) -> str:
    lines = [f"<b>{movie.title}</b>", f"🔢 Kod: <code>{movie.code}</code>"]
    lines.append(CONTENT_TYPE_LABELS.get(movie.content_type, "🎬 Kino"))

    if movie.categories:
        genres = ", ".join(category.name for category in movie.categories)
        lines.append(f"🎭 Janr: {genres}")
    if movie.year:
        lines.append(f"📅 Yil: {movie.year}")
    if movie.country:
        lines.append(f"🌍 Davlat: {movie.country}")
    if movie.duration:
        lines.append(f"⏱ Davomiyligi: {movie.duration}")
    if movie.language:
        lines.append(f"🗣 Til: {movie.language}")
    lines.append(f"👁 Ko'rishlar: {movie.views_count}")
    if movie.description:
        lines.append("")
        lines.append(movie.description)
    return "\n".join(lines)


def format_movie_list_item(index: int, movie: Movie) -> str:
    return f"{index}. {movie.title} — <code>{movie.code}</code>"

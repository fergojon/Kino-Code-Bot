from __future__ import annotations

from datetime import datetime, timedelta, timezone

from aiogram import F, Router
from aiogram.types import Message
from sqlalchemy.ext.asyncio import AsyncSession

from app.repositories.movie_repo import MovieRepository
from app.repositories.search_repo import SearchRepository
from app.repositories.user_repo import UserRepository

router = Router(name="admin_stats")


@router.message(F.text == "📊 Statistika")
async def show_stats(message: Message, session: AsyncSession) -> None:
    user_repo = UserRepository(session)
    movie_repo = MovieRepository(session)
    search_repo = SearchRepository(session)

    total_users = await user_repo.count_total()
    today_new_users = await user_repo.today_new_users()
    active_7d = await user_repo.count_active_since(datetime.now(timezone.utc) - timedelta(days=7))
    total_movies = await movie_repo.count_active()
    total_searches = await search_repo.count_total()
    today_searches = await user_repo.today_searches()
    top_movies = await movie_repo.top_popular(5)

    lines = [
        "📊 <b>Statistika</b>",
        "",
        f"👥 Jami foydalanuvchilar: <b>{total_users}</b>",
        f"🆕 Bugungi yangi foydalanuvchilar: <b>{today_new_users}</b>",
        f"📈 Faol foydalanuvchilar (7 kun): <b>{active_7d}</b>",
        f"🎬 Kinolar soni: <b>{total_movies}</b>",
        f"🔍 Jami qidiruvlar: <b>{total_searches}</b> (bugun: {today_searches})",
        "",
        "🔥 <b>Eng mashhur kinolar:</b>",
    ]
    if top_movies:
        for idx, movie in enumerate(top_movies, start=1):
            lines.append(f"{idx}. {movie.title} — 👁 {movie.views_count}")
    else:
        lines.append("— hozircha ma'lumot yo'q —")

    await message.answer("\n".join(lines))

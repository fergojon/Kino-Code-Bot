from __future__ import annotations

from sqlalchemy.ext.asyncio import AsyncSession

from app.repositories.movie_repo import MovieRepository
from app.repositories.search_repo import SearchRepository
from app.repositories.user_repo import UserRepository


class StatsRepository:
    """Aggregates numbers from other repositories for the admin dashboard."""

    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.users = UserRepository(session)
        self.movies = MovieRepository(session)
        self.searches = SearchRepository(session)

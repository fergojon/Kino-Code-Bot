from __future__ import annotations

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.movie import ContentType, Movie


class MovieRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get(self, movie_id: int) -> Movie | None:
        result = await self.session.execute(
            select(Movie).options(selectinload(Movie.categories)).where(Movie.id == movie_id)
        )
        return result.scalar_one_or_none()

    async def get_by_code(self, code: str) -> Movie | None:
        result = await self.session.execute(
            select(Movie).options(selectinload(Movie.categories)).where(
                Movie.code == code.strip(), Movie.is_active.is_(True)
            )
        )
        return result.scalar_one_or_none()

    async def code_exists(self, code: str) -> bool:
        result = await self.session.execute(select(Movie.id).where(Movie.code == code.strip()))
        return result.scalar_one_or_none() is not None

    async def create(
        self,
        *,
        code: str,
        title: str,
        content_type: ContentType,
        channel_id: int,
        channel_message_id: int | None,
        year: int | None = None,
        country: str | None = None,
        duration: str | None = None,
        language: str | None = None,
        description: str | None = None,
        poster_file_id: str | None = None,
        added_by: int | None = None,
    ) -> Movie:
        movie = Movie(
            code=code.strip(),
            title=title.strip(),
            content_type=content_type,
            channel_id=channel_id,
            channel_message_id=channel_message_id,
            year=year,
            country=country,
            duration=duration,
            language=language,
            description=description,
            poster_file_id=poster_file_id,
            added_by=added_by,
        )
        self.session.add(movie)
        await self.session.flush()
        return movie

    async def set_categories(self, movie: Movie, categories: list) -> None:
        movie.categories = categories
        await self.session.flush()

    async def update_field(self, movie: Movie, field: str, value) -> None:
        setattr(movie, field, value)
        await self.session.flush()

    async def delete(self, movie_id: int) -> Movie | None:
        movie = await self.get(movie_id)
        if movie is None:
            return None
        await self.session.delete(movie)
        await self.session.flush()
        return movie

    async def increment_views(self, movie_id: int) -> None:
        movie = await self.session.get(Movie, movie_id)
        if movie is not None:
            movie.views_count += 1
            await self.session.flush()

    async def search_by_title(self, query: str, limit: int = 20) -> list[Movie]:
        pattern = f"%{query.strip()}%"
        result = await self.session.execute(
            select(Movie)
            .options(selectinload(Movie.categories))
            .where(Movie.title.ilike(pattern), Movie.is_active.is_(True))
            .order_by(Movie.title)
            .limit(limit)
        )
        return list(result.scalars().all())

    async def list_by_type(
        self, content_type: ContentType, page: int = 0, page_size: int = 8
    ) -> tuple[list[Movie], int]:
        base = select(Movie).where(Movie.content_type == content_type, Movie.is_active.is_(True))
        count_result = await self.session.execute(select(func.count()).select_from(base.subquery()))
        total = count_result.scalar_one()
        result = await self.session.execute(
            base.options(selectinload(Movie.categories))
            .order_by(Movie.created_at.desc())
            .offset(page * page_size)
            .limit(page_size)
        )
        return list(result.scalars().all()), total

    async def list_by_category(
        self, category_id: int, page: int = 0, page_size: int = 8
    ) -> tuple[list[Movie], int]:
        base = (
            select(Movie)
            .join(Movie.categories)
            .where(Movie.categories.any(id=category_id), Movie.is_active.is_(True))
        )
        count_result = await self.session.execute(select(func.count()).select_from(base.subquery()))
        total = count_result.scalar_one()
        result = await self.session.execute(
            select(Movie)
            .options(selectinload(Movie.categories))
            .where(Movie.categories.any(id=category_id), Movie.is_active.is_(True))
            .order_by(Movie.created_at.desc())
            .offset(page * page_size)
            .limit(page_size)
        )
        return list(result.scalars().all()), total

    async def list_new(self, page: int = 0, page_size: int = 8) -> tuple[list[Movie], int]:
        base = select(Movie).where(Movie.is_active.is_(True))
        count_result = await self.session.execute(select(func.count()).select_from(base.subquery()))
        total = count_result.scalar_one()
        result = await self.session.execute(
            base.options(selectinload(Movie.categories))
            .order_by(Movie.created_at.desc())
            .offset(page * page_size)
            .limit(page_size)
        )
        return list(result.scalars().all()), total

    async def list_popular(self, page: int = 0, page_size: int = 8) -> tuple[list[Movie], int]:
        base = select(Movie).where(Movie.is_active.is_(True))
        count_result = await self.session.execute(select(func.count()).select_from(base.subquery()))
        total = count_result.scalar_one()
        result = await self.session.execute(
            base.options(selectinload(Movie.categories))
            .order_by(Movie.views_count.desc())
            .offset(page * page_size)
            .limit(page_size)
        )
        return list(result.scalars().all()), total

    async def list_all_admin(self, page: int = 0, page_size: int = 10) -> tuple[list[Movie], int]:
        base = select(Movie)
        count_result = await self.session.execute(select(func.count()).select_from(base.subquery()))
        total = count_result.scalar_one()
        result = await self.session.execute(
            base.options(selectinload(Movie.categories))
            .order_by(Movie.created_at.desc())
            .offset(page * page_size)
            .limit(page_size)
        )
        return list(result.scalars().all()), total

    async def count_active(self) -> int:
        result = await self.session.execute(select(func.count()).select_from(Movie).where(Movie.is_active.is_(True)))
        return result.scalar_one()

    async def top_popular(self, limit: int = 5) -> list[Movie]:
        result = await self.session.execute(
            select(Movie).where(Movie.is_active.is_(True)).order_by(Movie.views_count.desc()).limit(limit)
        )
        return list(result.scalars().all())

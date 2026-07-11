from __future__ import annotations

import enum
from datetime import datetime

from sqlalchemy import BigInteger, Boolean, Column, DateTime, Enum, ForeignKey, Integer, String, Table, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base


class ContentType(str, enum.Enum):
    MOVIE = "movie"
    SERIES = "series"
    CARTOON = "cartoon"


movie_categories = Table(
    "movie_categories",
    Base.metadata,
    Column("movie_id", ForeignKey("movies.id", ondelete="CASCADE"), primary_key=True),
    Column("category_id", ForeignKey("categories.id", ondelete="CASCADE"), primary_key=True),
)


class Movie(Base):
    """A single piece of content: a movie, a cartoon, or a series container."""

    __tablename__ = "movies"

    id: Mapped[int] = mapped_column(primary_key=True)
    code: Mapped[str] = mapped_column(String(32), unique=True, index=True, nullable=False)
    title: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    content_type: Mapped[ContentType] = mapped_column(
        Enum(ContentType, name="content_type", native_enum=False, length=16),
        default=ContentType.MOVIE,
        server_default=ContentType.MOVIE.value,
    )

    year: Mapped[int | None] = mapped_column(Integer, nullable=True)
    country: Mapped[str | None] = mapped_column(String(128), nullable=True)
    duration: Mapped[str | None] = mapped_column(String(64), nullable=True)
    language: Mapped[str | None] = mapped_column(String(64), nullable=True)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    poster_file_id: Mapped[str | None] = mapped_column(String(255), nullable=True)

    # Where the actual content lives in the private storage channel.
    # For series, this points to the series' cover/description message (if any);
    # individual episodes are stored in the `episodes` table.
    channel_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    channel_message_id: Mapped[int | None] = mapped_column(BigInteger, nullable=True)

    views_count: Mapped[int] = mapped_column(Integer, default=0, server_default="0")
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, server_default="true")

    added_by: Mapped[int | None] = mapped_column(BigInteger, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    categories: Mapped[list["Category"]] = relationship(
        secondary=movie_categories, back_populates="movies", lazy="selectin"
    )
    episodes: Mapped[list["Episode"]] = relationship(
        back_populates="movie", cascade="all, delete-orphan", order_by="Episode.season_number, Episode.episode_number"
    )
    favorites: Mapped[list["Favorite"]] = relationship(back_populates="movie", cascade="all, delete-orphan")

    def __repr__(self) -> str:  # pragma: no cover
        return f"<Movie id={self.id} code={self.code!r} title={self.title!r}>"

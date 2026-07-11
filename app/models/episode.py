from __future__ import annotations

from datetime import datetime

from sqlalchemy import BigInteger, DateTime, ForeignKey, Integer, String, UniqueConstraint, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base


class Episode(Base):
    """A single episode that belongs to a series-type Movie."""

    __tablename__ = "episodes"
    __table_args__ = (UniqueConstraint("movie_id", "season_number", "episode_number", name="uq_episode_position"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    movie_id: Mapped[int] = mapped_column(ForeignKey("movies.id", ondelete="CASCADE"), nullable=False)
    season_number: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    episode_number: Mapped[int] = mapped_column(Integer, nullable=False)
    code: Mapped[str] = mapped_column(String(32), unique=True, index=True, nullable=False)

    channel_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    channel_message_id: Mapped[int] = mapped_column(BigInteger, nullable=False)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    movie: Mapped["Movie"] = relationship(back_populates="episodes")

    def __repr__(self) -> str:  # pragma: no cover
        return f"<Episode id={self.id} movie_id={self.movie_id} S{self.season_number}E{self.episode_number}>"

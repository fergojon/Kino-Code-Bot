from __future__ import annotations

from datetime import date

from sqlalchemy import Date, Integer
from sqlalchemy.orm import Mapped, mapped_column

from app.database.base import Base


class DailyStatistics(Base):
    """Daily aggregated snapshot, incrementally updated as events happen."""

    __tablename__ = "statistics"

    day: Mapped[date] = mapped_column(Date, primary_key=True)
    new_users_count: Mapped[int] = mapped_column(Integer, default=0, server_default="0")
    searches_count: Mapped[int] = mapped_column(Integer, default=0, server_default="0")
    movie_requests_count: Mapped[int] = mapped_column(Integer, default=0, server_default="0")

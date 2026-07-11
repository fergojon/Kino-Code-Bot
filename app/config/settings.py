"""Application configuration loaded from environment variables."""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

BASE_DIR = Path(__file__).resolve().parent.parent.parent


class Settings(BaseSettings):
    """Central configuration object for the bot.

    Values are read from environment variables (Replit injects secrets and
    env vars directly into the process environment; a local ``.env`` file is
    also supported for convenience).
    """

    model_config = SettingsConfigDict(
        env_file=str(BASE_DIR / ".env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    bot_token: str = Field(alias="BOT_TOKEN")
    database_url: str = Field(alias="DATABASE_URL")

    admin_ids_raw: str = Field(default="", alias="ADMIN_IDS")
    storage_channel_id: int = Field(alias="STORAGE_CHANNEL_ID")

    flood_limit_seconds: float = Field(default=0.7, alias="FLOOD_LIMIT_SECONDS")
    broadcast_delay_seconds: float = Field(default=0.05, alias="BROADCAST_DELAY_SECONDS")
    page_size: int = Field(default=8, alias="PAGE_SIZE")

    log_level: str = Field(default="INFO", alias="LOG_LEVEL")

    @field_validator("database_url")
    @classmethod
    def _normalize_database_url(cls, value: str) -> str:
        """Force the asyncpg driver and strip psycopg2-only query params it rejects."""
        if value.startswith("postgresql+asyncpg://"):
            normalized = value
        elif value.startswith("postgresql://"):
            normalized = "postgresql+asyncpg://" + value[len("postgresql://"):]
        elif value.startswith("postgres://"):
            normalized = "postgresql+asyncpg://" + value[len("postgres://"):]
        else:
            normalized = value

        # asyncpg's connect() doesn't understand libpq-style query params such
        # as `sslmode`; drop the query string entirely (Replit's Postgres is
        # reached over a private, unencrypted local socket).
        if "?" in normalized:
            normalized = normalized.split("?", 1)[0]
        return normalized

    @property
    def admin_ids(self) -> set[int]:
        ids: set[int] = set()
        for chunk in self.admin_ids_raw.split(","):
            chunk = chunk.strip()
            if chunk:
                try:
                    ids.add(int(chunk))
                except ValueError:
                    continue
        return ids


@lru_cache
def get_settings() -> Settings:
    return Settings()  # type: ignore[call-arg]

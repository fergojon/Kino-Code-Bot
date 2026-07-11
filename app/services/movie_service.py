"""Business logic around delivering movie/episode content to users."""

from __future__ import annotations

from aiogram import Bot
from aiogram.exceptions import TelegramBadRequest

from app.models.episode import Episode
from app.models.movie import Movie
from app.repositories.episode_repo import EpisodeRepository
from app.repositories.movie_repo import MovieRepository


class MovieDeliveryError(Exception):
    """Raised when the underlying channel message can no longer be copied."""


class MovieService:
    def __init__(self, bot: Bot, movie_repo: MovieRepository, episode_repo: EpisodeRepository) -> None:
        self.bot = bot
        self.movie_repo = movie_repo
        self.episode_repo = episode_repo

    async def deliver_movie(self, chat_id: int, movie: Movie) -> None:
        if movie.channel_message_id is None:
            raise MovieDeliveryError("Kino uchun kanal xabari topilmadi.")
        try:
            await self.bot.copy_message(
                chat_id=chat_id,
                from_chat_id=movie.channel_id,
                message_id=movie.channel_message_id,
            )
        except TelegramBadRequest as exc:
            raise MovieDeliveryError(str(exc)) from exc
        await self.movie_repo.increment_views(movie.id)

    async def deliver_episode(self, chat_id: int, episode: Episode) -> None:
        try:
            await self.bot.copy_message(
                chat_id=chat_id,
                from_chat_id=episode.channel_id,
                message_id=episode.channel_message_id,
            )
        except TelegramBadRequest as exc:
            raise MovieDeliveryError(str(exc)) from exc
        await self.movie_repo.increment_views(episode.movie_id)

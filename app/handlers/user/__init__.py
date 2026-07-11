from aiogram import Router

from app.handlers.user import (
    cartoons,
    contact_admin,
    favorites,
    genres,
    help_,
    movie_code,
    new_movies,
    popular_movies,
    search,
    series,
    start,
)
from app.middlewares.subscription import SubscriptionMiddleware

user_router = Router(name="user")
user_router.message.middleware(SubscriptionMiddleware())
user_router.callback_query.middleware(SubscriptionMiddleware())

user_router.include_router(start.router)
user_router.include_router(movie_code.router)
user_router.include_router(search.router)
user_router.include_router(genres.router)
user_router.include_router(series.router)
user_router.include_router(cartoons.router)
user_router.include_router(new_movies.router)
user_router.include_router(popular_movies.router)
user_router.include_router(favorites.router)
user_router.include_router(contact_admin.router)
user_router.include_router(help_.router)

__all__ = ["user_router"]

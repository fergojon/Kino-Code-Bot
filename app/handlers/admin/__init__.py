from aiogram import Router

from app.filters.admin_filter import IsAdmin
from app.handlers.admin import broadcast, channels, content, episodes, genres, panel, settings, stats, users

admin_router = Router(name="admin")
admin_router.message.filter(IsAdmin())
admin_router.callback_query.filter(IsAdmin())

admin_router.include_router(panel.router)
admin_router.include_router(content.router)
admin_router.include_router(episodes.router)
admin_router.include_router(genres.router)
admin_router.include_router(channels.router)
admin_router.include_router(broadcast.router)
admin_router.include_router(stats.router)
admin_router.include_router(users.router)
admin_router.include_router(settings.router)

__all__ = ["admin_router"]

from __future__ import annotations

from aiogram import F, Router
from aiogram.types import Message
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import get_settings
from app.repositories.broadcast_repo import BroadcastRepository

router = Router(name="admin_settings")


@router.message(F.text == "⚙️ Sozlamalar")
async def show_settings(message: Message, session: AsyncSession) -> None:
    settings = get_settings()
    recent = await BroadcastRepository(session).list_recent(5)

    lines = [
        "⚙️ <b>Sozlamalar</b>",
        "",
        f"📦 Kino bazasi kanali (ID): <code>{settings.storage_channel_id}</code>",
        f"👮 Adminlar soni: <b>{len(settings.admin_ids)}</b>",
        f"⏱ Flood control: {settings.flood_limit_seconds} soniya",
        "",
        "📢 <b>So'nggi reklamalar:</b>",
    ]
    if recent:
        for log in recent:
            lines.append(
                f"— {log.created_at:%Y-%m-%d %H:%M} | {log.content_type} | ✅{log.sent_count} ❌{log.failed_count} / {log.total_count}"
            )
    else:
        lines.append("— hozircha reklama yuborilmagan —")

    await message.answer("\n".join(lines))

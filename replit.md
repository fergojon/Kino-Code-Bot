# KinoCodeBot

A Telegram bot (100% Uzbek UI) that lets users fetch movies/series/cartoons by code, search, browse by genre, and manage favorites — content is delivered via `copyMessage` from a private storage channel, never stored as local files. Includes a full `/admin` panel (content CRUD, genres, mandatory-subscription channels, broadcast, stats, user management).

## Run & Operate

- Workflow `KinoCodeBot` runs `python main.py` (aiogram long-polling) — restart it after any Python code change.
- `python -m alembic revision --autogenerate -m "..."` — generate a migration after changing a model in `app/models/`.
- `python -m alembic upgrade head` — apply migrations to the Replit-provisioned Postgres DB.
- Required secrets/env: `BOT_TOKEN` (secret), `ADMIN_IDS` (comma-separated Telegram user IDs), `STORAGE_CHANNEL_ID` (private channel id; bot must be admin there). `DATABASE_URL` is auto-provided by Replit's Postgres.
- Logs: `logs/bot.log` (all) and `logs/errors.log` (errors only), rotated.

## Stack

- Python 3.12, aiogram 3 (async, long-polling, `MemoryStorage` for FSM — single instance, no Redis needed)
- SQLAlchemy 2 (async) + asyncpg + Alembic migrations, on Replit's built-in PostgreSQL
- pydantic-settings for env-based config (`app/config/settings.py`)

## Where things live

- `main.py` — entrypoint: builds `Bot`/`Dispatcher`, wires middlewares, starts polling.
- `app/models/` — SQLAlchemy ORM models (movies, episodes, categories, users, favorites, required_channels, broadcast_logs, search_logs, statistics).
- `app/repositories/` — data-access layer, one repo per model.
- `app/services/` — business logic (subscription check, movie delivery via `copy_message`, broadcast sender).
- `app/handlers/user/` — user-facing flows; `app/handlers/admin/` — `/admin`-gated panel (filtered by `IsAdmin`).
- `app/middlewares/` — DB session injection, throttling, user upsert/ban check, mandatory-subscription gate (user router only), error logging.
- `app/keyboards/`, `app/states/` — reply/inline keyboards and FSM state groups.
- `alembic/` — migrations; source of truth for the DB schema (don't hand-edit tables).
- This repo also has an (unused-so-far) pnpm workspace scaffold at the root for potential future web/API artifacts — see the `pnpm-workspace` skill if that gets used.

## Architecture decisions

- Movies/cartoons/series share one `movies` table (`ContentType` enum); series episodes live in a separate `episodes` table, each with its own unique lookup `code` — so code-lookup works identically for movies and episodes.
- No file_id/local storage for actual content: every delivery re-copies the original channel message via `bot.copy_message`. `poster_file_id` is the one exception (decorative cover image only).
- Admins are env-configured (`ADMIN_IDS`), not a DB table — simpler and avoids a privilege-escalation surface.
- `DATABASE_URL` from Replit's Postgres includes `?sslmode=disable`, which asyncpg's `connect()` rejects; `Settings` strips the query string after normalizing the scheme to `postgresql+asyncpg://`.

## Product

- Users: `/start` (subscription-gated), lookup by code, text search, browse by genre/series/cartoons/new/popular, favorites, contact admin, help.
- Admins: `/admin` panel — add/edit/delete movies & series episodes, manage genres and mandatory channels, send broadcasts (text/photo/video/forward, with optional inline buttons), view stats, look up/ban users.

## User preferences

_None recorded yet._

## Gotchas

- Any DB model change needs an Alembic migration (`revision --autogenerate` + `upgrade head`) — the app does not auto-create tables.
- The subscription-gate middleware is only registered on `user_router`; admin flows intentionally bypass it.

## Pointers

- See the `pnpm-workspace` skill for workspace structure, TypeScript setup, and package details (only relevant if the JS side of this repo is used).

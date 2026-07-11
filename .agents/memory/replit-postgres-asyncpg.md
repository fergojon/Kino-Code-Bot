---
name: Replit Postgres + asyncpg
description: Replit's built-in Postgres DATABASE_URL is incompatible with asyncpg's connect() as-is.
---

Replit's provisioned Postgres exposes `DATABASE_URL` in the `postgresql://...?sslmode=disable` (libpq/psycopg2) style. SQLAlchemy's asyncpg dialect passes unknown query params straight to `asyncpg.connect()`, which raises `TypeError: connect() got an unexpected keyword argument 'sslmode'`.

**Why:** asyncpg doesn't understand libpq-style query params like `sslmode`; it uses its own `ssl=` kwarg instead. Replit's local Postgres connection doesn't need TLS anyway (private socket).

**How to apply:** When building a SQLAlchemy async engine against Replit's Postgres, normalize the URL scheme to `postgresql+asyncpg://` AND drop the query string entirely before passing it to `create_async_engine`. Don't try to translate `sslmode` into an asyncpg-compatible param unless you actually need TLS.

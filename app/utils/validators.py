"""Small, dependency-free input validators used across FSM handlers."""

from __future__ import annotations

import re

CODE_PATTERN = re.compile(r"^[A-Za-z0-9_\-]{1,32}$")


def is_valid_code(value: str) -> bool:
    return bool(CODE_PATTERN.match(value.strip()))


def parse_year(value: str) -> int | None:
    value = value.strip()
    if not value.isdigit():
        return None
    year = int(value)
    if 1888 <= year <= 2100:
        return year
    return None


def parse_positive_int(value: str) -> int | None:
    value = value.strip()
    if not value.isdigit():
        return None
    number = int(value)
    return number if number > 0 else None


def truncate(text: str, limit: int = 900) -> str:
    text = text.strip()
    if len(text) <= limit:
        return text
    return text[: limit - 1].rstrip() + "\u2026"

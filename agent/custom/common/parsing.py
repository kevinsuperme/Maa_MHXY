"""Parsing helpers for OCR numeric values."""
from __future__ import annotations

import re


def parse_int_or_none(text: str | None) -> int | None:
    if text is None:
        return None
    try:
        return int(str(text).strip())
    except (TypeError, ValueError):
        return None


def parse_vitality_current(text: str | None) -> int | None:
    if text is None:
        return None
    match = re.match(r"^\s*(\d+)\s*/", str(text))
    if not match:
        return None
    return int(match.group(1))

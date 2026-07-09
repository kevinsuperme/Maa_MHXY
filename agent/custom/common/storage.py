"""Small storage parsing helpers that are safe for corrupted or missing data."""
from __future__ import annotations

from typing import Any, Mapping


def get_int(storage: Mapping[str, Any], section: str, key: str, default: int = 0) -> int:
    try:
        value = storage.get(section, {}).get(key, default)  # type: ignore[union-attr]
        return int(value)
    except Exception:
        return default

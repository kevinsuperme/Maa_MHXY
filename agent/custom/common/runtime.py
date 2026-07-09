"""Runtime-safe parsing helpers for custom actions and recognitions."""
from __future__ import annotations

import json
from collections.abc import Mapping
from typing import Any


def coerce_int(value: Any, default: int = 0) -> int:
    """Return ``value`` as int, falling back for missing/corrupted inputs."""
    if value is None:
        return default
    try:
        return int(value)
    except (TypeError, ValueError):
        return default


def parse_action_param(raw_param: Any) -> dict[str, Any]:
    """Parse Maa ``custom_action_param`` values into a dict without raising."""
    if raw_param is None:
        return {}
    if isinstance(raw_param, dict):
        return dict(raw_param)
    if isinstance(raw_param, Mapping):
        return dict(raw_param.items())
    if not isinstance(raw_param, str):
        return {}
    try:
        parsed = json.loads(raw_param)
    except (TypeError, ValueError, json.JSONDecodeError):
        return {}
    return parsed if isinstance(parsed, dict) else {}


def first_non_empty(mapping: Mapping[str, Any], *keys: str, default: str = "") -> str:
    for key in keys:
        value = mapping.get(key)
        if value is not None and str(value).strip():
            return str(value)
    return default


__all__ = ["coerce_int", "parse_action_param", "first_non_empty"]

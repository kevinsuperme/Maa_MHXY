"""Safe network helpers used by optional online integrations."""
from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Any, Mapping

import requests


@dataclass(frozen=True)
class JsonPostResult:
    ok: bool
    status_code: int | None = None
    data: Any = None
    error: str = ""


def env_config(mapping: Mapping[str, str]) -> tuple[dict[str, str], list[str]]:
    values: dict[str, str] = {}
    missing: list[str] = []
    for key, env_name in mapping.items():
        value = os.environ.get(env_name, "")
        values[key] = value
        if not value:
            missing.append(env_name)
    return values, missing


def safe_post_json(url: str, headers: Mapping[str, str], payload: Any, timeout: float = 10.0) -> JsonPostResult:
    if not url:
        return JsonPostResult(ok=False, error="empty url")
    try:
        response = requests.post(url, headers=dict(headers), json=payload, timeout=timeout)
        response.raise_for_status()
        try:
            data = response.json()
        except ValueError:
            data = response.text
        return JsonPostResult(ok=True, status_code=response.status_code, data=data)
    except Exception as exc:
        status_code = getattr(getattr(exc, "response", None), "status_code", None)
        return JsonPostResult(ok=False, status_code=status_code, error=str(exc))

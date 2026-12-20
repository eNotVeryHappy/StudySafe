"""Saved network results for offline demos.

STUDYSAFE_DEMO_MODE=1   serve web search, RDAP and page fetches from app/data/demo_cache.json
                        when a saved entry exists; otherwise call the real service.
STUDYSAFE_DEMO_RECORD=1 call the real services and save what they return (used by
                        scripts/build_demo_cache.py while the network is up).
"""
from __future__ import annotations

import json
import os
import threading
from pathlib import Path
from typing import Any

CACHE_PATH = Path(__file__).resolve().parent.parent / "data" / "demo_cache.json"
KINDS = ("search", "rdap", "fetch")

_lock = threading.Lock()
_cache: dict[str, dict[str, Any]] | None = None


def _truthy(name: str) -> bool:
    return os.getenv(name, "").strip().lower() in ("1", "true", "yes", "on")


def is_demo_mode() -> bool:
    return _truthy("STUDYSAFE_DEMO_MODE")


def is_recording() -> bool:
    return _truthy("STUDYSAFE_DEMO_RECORD")


def _load() -> dict[str, dict[str, Any]]:
    global _cache
    if _cache is None:
        data: dict[str, dict[str, Any]] = {}
        if CACHE_PATH.exists():
            with CACHE_PATH.open("r", encoding="utf-8") as fh:
                data = json.load(fh)
        for kind in KINDS:
            data.setdefault(kind, {})
        _cache = data
    return _cache


def reset() -> None:
    """Forget the in-memory copy (tests and the build script use this)."""
    global _cache
    _cache = None


def get(kind: str, key: str) -> Any | None:
    if not is_demo_mode() or is_recording():
        return None
    return _load().get(kind, {}).get(key)


def record(kind: str, key: str, value: Any) -> None:
    if not is_recording():
        return
    with _lock:
        _load()[kind][key] = value


def save() -> Path:
    with _lock:
        data = _load()
        CACHE_PATH.write_text(json.dumps(data, ensure_ascii=False, indent=2, sort_keys=True), encoding="utf-8")
    return CACHE_PATH

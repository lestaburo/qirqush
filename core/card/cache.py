from __future__ import annotations

import time
from pathlib import Path

from PIL import ImageFont

from core.card.config import (
    CARD_CACHE_MAX,
    CARD_TTL_SEC,
    FONT_CANDIDATES_BOLD,
    FONT_CANDIDATES_REGULAR,
)

_FONT_CACHE: dict[tuple[int, bool], ImageFont.ImageFont] = {}
_CARD_CACHE: dict[tuple, tuple[float, bytes]] = {}


def load_font(size: int, *, bold: bool = False) -> ImageFont.ImageFont:
    key = (size, bold)
    if (cached := _FONT_CACHE.get(key)) is not None:
        return cached
    paths = FONT_CANDIDATES_BOLD if bold else FONT_CANDIDATES_REGULAR
    for p in paths:
        if Path(p).exists():
            try:
                _FONT_CACHE[key] = ImageFont.truetype(p, size=size)
                return _FONT_CACHE[key]
            except OSError:
                continue
    _FONT_CACHE[key] = ImageFont.load_default()
    return _FONT_CACHE[key]


def cache_get(key: tuple) -> bytes | None:
    entry = _CARD_CACHE.get(key)
    if entry is None:
        return None
    ts, data = entry
    if (time.monotonic() - ts) > CARD_TTL_SEC:
        _CARD_CACHE.pop(key, None)
        return None
    return data


def cache_set(key: tuple, data: bytes) -> None:
    if len(_CARD_CACHE) >= CARD_CACHE_MAX:
        oldest = min(_CARD_CACHE, key=lambda k: _CARD_CACHE[k][0])
        _CARD_CACHE.pop(oldest, None)
    _CARD_CACHE[key] = (time.monotonic(), data)

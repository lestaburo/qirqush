from __future__ import annotations

import io
import time
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from core.card_config import (
    _FONT_CANDIDATES_BOLD,
    _FONT_CANDIDATES_REGULAR,
    BG_COLOR,
    BORDER_COLOR,
    CARD_CACHE_MAX,
    CARD_TTL_SEC,
    PANEL_COLOR,
)

_FONT_CACHE: dict[tuple[int, bool], ImageFont.ImageFont] = {}
_CARD_CACHE: dict[tuple, tuple[float, bytes]] = {}


def load_font(size: int, *, bold: bool = False) -> ImageFont.ImageFont:
    key = (size, bold)
    cached = _FONT_CACHE.get(key)
    if cached is not None:
        return cached

    candidates = _FONT_CANDIDATES_BOLD if bold else _FONT_CANDIDATES_REGULAR
    for path in candidates:
        if Path(path).exists():
            try:
                font = ImageFont.truetype(path, size=size)
                _FONT_CACHE[key] = font
                return font
            except OSError:
                continue

    fallback = ImageFont.load_default()
    _FONT_CACHE[key] = fallback
    return fallback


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
        oldest_key = min(_CARD_CACHE, key=lambda k: _CARD_CACHE[k][0])
        _CARD_CACHE.pop(oldest_key, None)
    _CARD_CACHE[key] = (time.monotonic(), data)


def create_card_canvas(
    width: int,
    height: int,
    pad: int,
    radius: int,
) -> tuple[Image.Image, ImageDraw.ImageDraw]:
    img = Image.new("RGB", (width, height), color=BG_COLOR)
    draw = ImageDraw.Draw(img)
    draw.rounded_rectangle(
        [pad, pad, width - pad, height - pad],
        radius=radius,
        fill=PANEL_COLOR,
        outline=BORDER_COLOR,
        width=2,
    )
    return img, draw


def encode_png(img: Image.Image) -> bytes:
    buf = io.BytesIO()
    img.save(buf, format="PNG", optimize=False, compress_level=3)
    return buf.getvalue()
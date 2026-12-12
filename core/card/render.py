from __future__ import annotations

import io

from PIL import Image, ImageDraw, ImageFont

from core.card.config import (
    ACCENT,
    BG_COLOR,
    BORDER_COLOR,
    PANEL_COLOR,
    TEXT_MUTED,
    TEXT_PRIMARY,
)


def create_card_canvas(
    width: int, height: int, pad: int, radius: int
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


def draw_card_header(
    draw: ImageDraw.ImageDraw,
    x: int,
    y: int,
    dot_size: int,
    label: str,
    title: str,
    f_brand: ImageFont.ImageFont,
    f_city: ImageFont.ImageFont,
    title_max_len: int,
) -> int:
    draw.ellipse([x, y + 6, x + dot_size, y + 6 + dot_size], fill=ACCENT)
    draw.text((x + dot_size + 10, y), label, font=f_brand, fill=TEXT_MUTED)
    next_y = y + dot_size + 26
    draw.text((x, next_y), title[:title_max_len], font=f_city, fill=TEXT_PRIMARY)
    return next_y


def encode_png(img: Image.Image) -> bytes:
    buf = io.BytesIO()
    img.save(buf, format="PNG", optimize=False, compress_level=3)
    return buf.getvalue()

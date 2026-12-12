from __future__ import annotations

import io
from pathlib import Path

from PIL import Image, ImageDraw

from core.card.config import (
    ACCENT,
    CLOUD_CODES,
    RAIN_CODES,
    SNOW_CODES,
    STORM_CODES,
    WEATHER_ICONS_DIR,
)

_SVG_SOURCE_CACHE: dict[str, str] = {}
_RENDERED_ICON_CACHE: dict[tuple[str, int, tuple[int, int, int]], Image.Image] = {}


def resolve_weather_icon_name(weather_code: int, precip_prob: int | float = 0) -> str:
    prob = float(precip_prob or 0)
    if weather_code in STORM_CODES:
        return "storm"
    if weather_code in SNOW_CODES:
        return "snow"
    if weather_code in RAIN_CODES or prob >= 60:
        return "rain"
    if weather_code in CLOUD_CODES:
        return "cloud"
    return "sun"


def load_svg_sources(icons_dir: Path = WEATHER_ICONS_DIR) -> dict[str, str]:
    if _SVG_SOURCE_CACHE:
        return _SVG_SOURCE_CACHE
    if not icons_dir.exists():
        return {}
    for svg_path in sorted(icons_dir.glob("*.svg")):
        _SVG_SOURCE_CACHE[svg_path.stem] = svg_path.read_text(encoding="utf-8")
    return _SVG_SOURCE_CACHE


def _rasterize_svg(svg_text: str, size: int, color: tuple[int, int, int]) -> Image.Image:
    import cairosvg  # type: ignore[import-not-found]

    hex_color = f"#{color[0]:02x}{color[1]:02x}{color[2]:02x}"
    colored_svg = svg_text.replace("currentColor", hex_color)
    png_bytes = cairosvg.svg2png(
        bytestring=colored_svg.encode("utf-8"),
        output_width=size,
        output_height=size,
    )
    return Image.open(io.BytesIO(png_bytes)).convert("RGBA")


def preload_weather_icons(
    sizes: tuple[int, ...] = (32, 88),
    color: tuple[int, int, int] = ACCENT,
) -> None:
    sources = load_svg_sources()
    for name, svg_text in sources.items():
        for size in sizes:
            key = (name, size, color)
            if key not in _RENDERED_ICON_CACHE:
                _RENDERED_ICON_CACHE[key] = _rasterize_svg(svg_text, size, color)


def draw_weather_icon(
    draw: ImageDraw.ImageDraw,
    x: int,
    y: int,
    size: int,
    weather_code: int,
    precip_prob: int | float = 0,
    color: tuple[int, int, int] = ACCENT,
) -> None:
    name = resolve_weather_icon_name(weather_code, precip_prob)
    key = (name, size, color)
    icon = _RENDERED_ICON_CACHE.get(key)
    if icon is None:
        svg_text = load_svg_sources().get(name)
        if not svg_text:
            return
        icon = _rasterize_svg(svg_text, size, color)
        _RENDERED_ICON_CACHE[key] = icon
    draw._image.paste(icon, (x, y), icon)
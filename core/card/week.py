from __future__ import annotations

from PIL import ImageDraw, ImageFont

from core.card.config import (
    ACCENT, BORDER_COLOR, ROW_BG, TEXT_MUTED, TEXT_PRIMARY, TODAY_BG,
    WEEK_HEIGHT, WEEK_PAD, WEEK_RADIUS, WEEK_ROW_GAP, WEEK_ROW_H, WEEK_WIDTH,
)
from core.card.icons import draw_weather_icon
from core.i18n import format_short_date, normalize_lang
from core.models import Forecast

from core.card.cache import cache_get, cache_set, load_font
from core.card.render import create_card_canvas, draw_card_header, encode_png


def _draw_week_row(
    draw: ImageDraw.ImageDraw, day: object, row_y: int, inner_x: int, inner_w: int,
    right_edge: int, norm: str, is_today: bool, f_row: ImageFont.ImageFont, f_row_b: ImageFont.ImageFont,
) -> None:
    draw.rounded_rectangle(
        [inner_x, row_y, right_edge, row_y + WEEK_ROW_H], radius=14,
        fill=TODAY_BG if is_today else ROW_BG, outline=ACCENT if is_today else BORDER_COLOR,
        width=2 if is_today else 1,
    )
    tmin, tmax = round(day.temp_min), round(day.temp_max)
    hi = f"{tmax:+d}°" if tmax != 0 else "0°"
    lo = f"{tmin:+d}°" if tmin != 0 else "0°"
    rain_prob = round(day.precipitation_probability_max or 0)
    rain_str = f"{rain_prob}%" if rain_prob > 0 else "—"

    draw_weather_icon(draw, inner_x + 18, row_y + 13, 32, day.weather_code, rain_prob, ACCENT)
    draw.text((inner_x + 64, row_y + 15), format_short_date(day.date, norm), font=f_row_b, fill=TEXT_PRIMARY)
    draw.text(
        (inner_x + int(inner_w * 0.44), row_y + 15), f"{hi} / {lo}",
        font=f_row_b if is_today else f_row, fill=TEXT_PRIMARY if is_today else TEXT_MUTED,
    )
    rain_w = draw.textbbox((0, 0), rain_str, font=f_row)[2]
    draw.text(
        (right_edge - 24 - rain_w, row_y + 15), rain_str,
        font=f_row, fill=TEXT_PRIMARY if rain_prob >= 50 else TEXT_MUTED,
    )


def render_week_card(forecast: Forecast, *, lang: str = "en") -> bytes:
    """Сгенерировать широкоформатную PNG-карточку прогноза на неделю."""
    norm = normalize_lang(lang)
    title = forecast.location.display_name or forecast.location.name
    days = (forecast.daily or [])[:7]
    cache_key = (
        "week_wide_v1", title, norm,
        tuple((d.date.isoformat(), d.weather_code, round(d.temp_min), round(d.temp_max),
               round(d.precipitation_probability_max or 0)) for d in days),
    )
    if (cached := cache_get(cache_key)) is not None:
        return cached

    img, draw = create_card_canvas(WEEK_WIDTH, WEEK_HEIGHT, WEEK_PAD, WEEK_RADIUS)
    f_brand, f_city = load_font(21, bold=True), load_font(40, bold=True)
    f_row, f_row_b = load_font(25), load_font(25, bold=True)
    inner_x = WEEK_PAD + 32
    inner_w = WEEK_WIDTH - inner_x * 2
    header = "qırquş · 7-day forecast" if norm == "en" else "qırquş · прогноз на неделю"
    y = draw_card_header(draw, inner_x, WEEK_PAD + 26, 13, header, title, f_brand, f_city, 44) + 58

    for idx, day in enumerate(days):
        _draw_week_row(
            draw, day, y + idx * (WEEK_ROW_H + WEEK_ROW_GAP), inner_x, inner_w,
            inner_x + inner_w, norm, idx == 0, f_row, f_row_b,
        )

    data = encode_png(img)
    cache_set(cache_key, data)
    return data
from __future__ import annotations

import io
import logging
import time
from datetime import date
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from core.i18n import normalize_lang
from core.models import Forecast

log = logging.getLogger(__name__)

_FONT_CANDIDATES_BOLD = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf",
]

_FONT_CANDIDATES_REGULAR = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
    "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf",
]

_FONT_CACHE: dict[tuple[int, bool], ImageFont.ImageFont] = {}
_CARD_CACHE: dict[tuple, tuple[float, bytes]] = {}
_CARD_TTL_SEC = 180.0
_CARD_CACHE_MAX = 256

_MONTHS_SHORT_RU = [
    "янв.",
    "фев.",
    "мар.",
    "апр.",
    "мая",
    "июн.",
    "июл.",
    "авг.",
    "сен.",
    "окт.",
    "ноя.",
    "дек.",
]
_MONTHS_SHORT_EN = [
    "Jan",
    "Feb",
    "Mar",
    "Apr",
    "May",
    "Jun",
    "Jul",
    "Aug",
    "Sep",
    "Oct",
    "Nov",
    "Dec",
]
_WEEKDAYS_SHORT_RU = ["пн", "вт", "ср", "чт", "пт", "сб", "вс"]
_WEEKDAYS_SHORT_EN = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]

_SNOW_CODES = {71, 73, 75, 77, 85, 86}
_STORM_CODES = {95, 96, 99}
_RAIN_CODES = {51, 53, 55, 61, 63, 65, 80, 81, 82}
_CLOUD_CODES = {1, 2, 3, 45, 48}


def _load_font(size: int, *, bold: bool = False) -> ImageFont.ImageFont:
    key = (size, bold)
    cached = _FONT_CACHE.get(key)
    if cached is not None:
        return cached

    candidates = _FONT_CANDIDATES_BOLD if bold else _FONT_CANDIDATES_REGULAR
    for p in candidates:
        if Path(p).exists():
            try:
                font = ImageFont.truetype(p, size=size)
                _FONT_CACHE[key] = font
                return font
            except OSError:
                continue

    fallback = ImageFont.load_default()
    _FONT_CACHE[key] = fallback
    return fallback


def _cache_get(key: tuple) -> bytes | None:
    entry = _CARD_CACHE.get(key)
    if entry is None:
        return None
    ts, data = entry
    if (time.monotonic() - ts) > _CARD_TTL_SEC:
        _CARD_CACHE.pop(key, None)
        return None
    return data


def _cache_set(key: tuple, data: bytes) -> None:
    if len(_CARD_CACHE) >= _CARD_CACHE_MAX:
        oldest_key = min(_CARD_CACHE, key=lambda k: _CARD_CACHE[k][0])
        _CARD_CACHE.pop(oldest_key, None)
    _CARD_CACHE[key] = (time.monotonic(), data)


def _format_weekday_short_date(d: date, lang: str) -> str:
    norm = normalize_lang(lang)
    if norm == "ru":
        wd = _WEEKDAYS_SHORT_RU[d.weekday()]
        mon = _MONTHS_SHORT_RU[d.month - 1]
        return f"{wd}, {d.day} {mon}"
    wd = _WEEKDAYS_SHORT_EN[d.weekday()]
    mon = _MONTHS_SHORT_EN[d.month - 1]
    return f"{wd}, {mon} {d.day}"


def _px(origin: float, scale: float, coord24: float) -> float:
    return origin + (coord24 / 24.0) * scale


def _cubic_bezier(
    p0: tuple[float, float],
    p1: tuple[float, float],
    p2: tuple[float, float],
    p3: tuple[float, float],
    steps: int = 18,
) -> list[tuple[float, float]]:
    pts: list[tuple[float, float]] = []
    for i in range(steps + 1):
        t = i / steps
        mt = 1.0 - t
        x = (mt**3) * p0[0] + 3 * (mt**2) * t * p1[0] + 3 * mt * (t**2) * p2[0] + (t**3) * p3[0]
        y = (mt**3) * p0[1] + 3 * (mt**2) * t * p1[1] + 3 * mt * (t**2) * p2[1] + (t**3) * p3[1]
        pts.append((x, y))
    return pts


def _draw_polyline_24(
    draw: ImageDraw.ImageDraw,
    x: float,
    y: float,
    size: float,
    pts24: list[tuple[float, float]],
    color: tuple[int, int, int],
    lw: int,
) -> None:
    if len(pts24) < 2:
        return
    mapped = [(_px(x, size, px), _px(y, size, py)) for px, py in pts24]
    draw.line(mapped, fill=color, width=lw, joint="curve")


def _draw_precip_cloud_24(
    draw: ImageDraw.ImageDraw,
    x: float,
    y: float,
    size: float,
    color: tuple[int, int, int],
    lw: int,
    *,
    is_storm: bool = False,
) -> None:
    # Точные кривые из SVG для rain/snow/storm (viewBox="0 0 24 24")
    if is_storm:
        # M6 16.5h11a4 4 0 0 0 .8-7.9A5.5 5.5 0 0 0 7.2 7.5 3.5 3.5 0 0 0 6 14.5
        c1 = _cubic_bezier((17.0, 16.5), (19.2, 16.5), (21.0, 14.7), (21.0, 12.5))
        c2 = _cubic_bezier((21.0, 10.3), (19.4, 8.8), (17.8, 8.6), (17.8, 8.6))
        c3 = _cubic_bezier((16.9, 5.4), (13.6, 3.8), (10.3, 4.9), (7.2, 7.5))
        c4 = _cubic_bezier((5.1, 7.5), (3.5, 9.1), (3.5, 11.0), (3.5, 11.0))
        c5 = _cubic_bezier((3.5, 12.9), (4.8, 14.5), (6.0, 14.5), (6.0, 14.5))
        poly = [(6.0, 16.5), (17.0, 16.5)] + c1[1:] + c2[1:] + c3[1:] + c4[1:] + c5[1:]
    else:
        # M6 16h11a4 4 0 0 0 .8-7.9A5.5 5.5 0 0 0 7.2 7 3.5 3.5 0 0 0 6 14
        c1 = _cubic_bezier((17.0, 16.0), (19.2, 16.0), (21.0, 14.2), (21.0, 12.0))
        c2 = _cubic_bezier((21.0, 9.8), (19.4, 8.3), (17.8, 8.1), (17.8, 8.1))
        c3 = _cubic_bezier((16.9, 4.9), (13.6, 3.3), (10.3, 4.4), (7.2, 7.0))
        c4 = _cubic_bezier((5.1, 7.0), (3.5, 8.6), (3.5, 10.5), (3.5, 10.5))
        c5 = _cubic_bezier((3.5, 12.4), (4.8, 14.0), (6.0, 14.0), (6.0, 14.0))
        poly = [(6.0, 16.0), (17.0, 16.0)] + c1[1:] + c2[1:] + c3[1:] + c4[1:] + c5[1:]
    _draw_polyline_24(draw, x, y, size, poly, color, lw)


def _draw_overcast_cloud_24(
    draw: ImageDraw.ImageDraw,
    x: float,
    y: float,
    size: float,
    color: tuple[int, int, int],
    lw: int,
) -> None:
    # M17.5 19H7a4.5 4.5 0 0 1-.4-9A6 6 0 0 1 18.2 8.5 4 4 0 0 1 17.5 19Z
    a1 = _cubic_bezier((7.0, 19.0), (4.5, 19.0), (2.5, 17.0), (2.5, 14.5))
    a2 = _cubic_bezier((2.5, 12.1), (4.3, 10.2), (6.6, 10.0), (6.6, 10.0))
    a3 = _cubic_bezier((7.4, 6.2), (11.2, 4.0), (14.9, 5.2), (18.2, 8.5))
    a4 = _cubic_bezier((20.4, 8.5), (22.0, 10.3), (22.0, 12.5), (22.0, 14.5))
    a5 = _cubic_bezier((22.0, 17.0), (20.0, 19.0), (17.5, 19.0), (17.5, 19.0))
    poly = [(17.5, 19.0), (7.0, 19.0)] + a1[1:] + a2[1:] + a3[1:] + a4[1:] + a5[1:]
    _draw_polyline_24(draw, x, y, size, poly, color, lw)


def _draw_weather_icon(
    draw: ImageDraw.ImageDraw,
    x: int,
    y: int,
    size: int,
    weather_code: int,
    precip_prob: int | float = 0,
    color: tuple[int, int, int] = (37, 107, 255),
) -> None:
    """Отрисовать иконку погоды по сетке 24x24 в точном соответствии с SVG миниаппа."""
    prob = float(precip_prob or 0)
    is_snow = weather_code in _SNOW_CODES
    is_storm = weather_code in _STORM_CODES
    is_rain = is_storm or (weather_code in _RAIN_CODES) or (prob >= 60)
    is_cloud = is_rain or is_snow or (weather_code in _CLOUD_CODES)

    lw = max(2, round(size / 12.5))
    s = float(size)
    fx = float(x)
    fy = float(y)

    if is_storm:
        _draw_precip_cloud_24(draw, fx, fy, s, color, lw, is_storm=True)
        _draw_polyline_24(
            draw,
            fx,
            fy,
            s,
            [(13.0, 13.0), (10.5, 18.0), (13.5, 18.0), (11.0, 22.5)],
            color,
            lw,
        )
        return

    if is_snow:
        _draw_precip_cloud_24(draw, fx, fy, s, color, lw, is_storm=False)
        r_dot = max(2, round(lw * 0.72))
        for cx24, cy24 in ((9.0, 19.0), (12.0, 21.0), (15.0, 19.0)):
            dx = _px(fx, s, cx24)
            dy = _px(fy, s, cy24)
            draw.ellipse([dx - r_dot, dy - r_dot, dx + r_dot, dy + r_dot], fill=color)
        return

    if is_rain:
        _draw_precip_cloud_24(draw, fx, fy, s, color, lw, is_storm=False)
        for x1_24, x2_24 in ((8.5, 7.5), (12.5, 11.5), (16.5, 15.5)):
            _draw_polyline_24(
                draw,
                fx,
                fy,
                s,
                [(x1_24, 18.5), (x2_24, 21.5)],
                color,
                lw,
            )
        return

    if is_cloud:
        _draw_overcast_cloud_24(draw, fx, fy, s, color, lw)
        return

    cx = _px(fx, s, 12.0)
    cy = _px(fy, s, 12.0)
    r_sun = (4.5 / 24.0) * s
    draw.ellipse([cx - r_sun, cy - r_sun, cx + r_sun, cy + r_sun], outline=color, width=lw)

    rays = [
        ((12.0, 2.5), (12.0, 5.0)),
        ((12.0, 19.0), (12.0, 21.5)),
        ((2.5, 12.0), (5.0, 12.0)),
        ((19.0, 12.0), (21.5, 12.0)),
        ((4.9, 4.9), (6.7, 6.7)),
        ((17.3, 17.3), (19.1, 19.1)),
        ((4.9, 19.1), (6.7, 17.3)),
        ((17.3, 6.7), (19.1, 4.9)),
    ]
    for p_start, p_end in rays:
        _draw_polyline_24(draw, fx, fy, s, [p_start, p_end], color, lw)


def render_forecast_card(
    forecast: Forecast,
    advice: object | None = None,
    *,
    lang: str = "en",
) -> bytes:
    """Сгенерировать минималистичную PNG-карточку прогноза и слоёв с акцентом #256BFF."""
    norm = normalize_lang(lang)
    cur = forecast.current
    t = forecast.today
    top_item = getattr(advice, "top_item", None) if advice is not None else None
    title = forecast.location.display_name or forecast.location.name

    cache_key = (
        "now_svg_v1",
        title,
        norm,
        cur.weather_code,
        round(cur.temperature),
        round(cur.feels_like),
        round(cur.wind_speed),
        round(cur.humidity),
        round(t.precipitation_probability_max or 0),
        top_item,
    )
    cached = _cache_get(cache_key)
    if cached is not None:
        return cached

    width, height = 1080, 640

    bg_color = (15, 16, 19)
    panel_color = (24, 26, 31)
    border_color = (46, 50, 59)
    text_primary = (244, 245, 247)
    text_muted = (156, 163, 175)
    accent = (37, 107, 255)  # #256BFF

    img = Image.new("RGB", (width, height), color=bg_color)
    draw = ImageDraw.Draw(img)

    pad = 36
    draw.rounded_rectangle(
        [pad, pad, width - pad, height - pad],
        radius=28,
        fill=panel_color,
        outline=border_color,
        width=2,
    )

    f_brand = _load_font(22, bold=True)
    f_city = _load_font(44, bold=True)
    f_sub = _load_font(24, bold=False)
    f_temp = _load_font(124, bold=True)
    f_body = _load_font(26, bold=False)

    inner_x = pad + 40
    y = pad + 34

    draw.ellipse([inner_x, y + 6, inner_x + 14, y + 20], fill=accent)
    draw.text((inner_x + 24, y), "qırquş · forecast", font=f_brand, fill=text_muted)

    y += 46
    draw.text((inner_x, y), title[:38], font=f_city, fill=text_primary)

    temp_val = round(cur.temperature)
    feels_val = round(cur.feels_like)
    temp_str = f"{temp_val}°"

    y += 72
    _draw_weather_icon(
        draw,
        x=inner_x,
        y=y + 18,
        size=88,
        weather_code=cur.weather_code,
        precip_prob=t.precipitation_probability_max,
        color=accent,
    )
    draw.text((inner_x + 110, y), temp_str, font=f_temp, fill=text_primary)

    stats_x = inner_x + 382
    stats_y = y + 22
    if norm == "ru":
        feels_line = f"Ощущается как {feels_val}°"
        wind_line = f"Ветер {round(cur.wind_speed)} км/ч · Влажность {round(cur.humidity)}%"
        layer_line = (
            f"Рекомендация: {top_item}" if top_item else "Проверь ветер и осадки перед выходом"
        )
    else:
        feels_line = f"Feels like {feels_val}°"
        wind_line = f"Wind {round(cur.wind_speed)} km/h · Humidity {round(cur.humidity)}%"
        layer_line = (
            f"Tip: {top_item}" if top_item else "Check wind & rain chance before heading out"
        )

    draw.text((stats_x, stats_y), feels_line, font=f_sub, fill=text_primary)
    draw.text((stats_x, stats_y + 42), wind_line, font=f_sub, fill=text_muted)

    divider_y = height - pad - 112
    draw.line(
        [(inner_x, divider_y), (width - pad - 40, divider_y)],
        fill=border_color,
        width=2,
    )
    draw.text((inner_x, divider_y + 24), layer_line[:66], font=f_body, fill=text_primary)

    buf = io.BytesIO()
    img.save(buf, format="PNG", optimize=False, compress_level=3)
    data = buf.getvalue()
    _cache_set(cache_key, data)
    return data


def render_week_card(forecast: Forecast, *, lang: str = "en") -> bytes:
    """Сгенерировать широкоформатную PNG-карточку прогноза на неделю на всю ширину."""
    norm = normalize_lang(lang)
    title = forecast.location.display_name or forecast.location.name
    days = (forecast.daily or [])[:7]

    cache_key = (
        "week_wide_v1",
        title,
        norm,
        tuple(
            (
                d.date.isoformat(),
                d.weather_code,
                round(d.temp_min),
                round(d.temp_max),
                round(d.precipitation_probability_max or 0),
            )
            for d in days
        ),
    )
    cached = _cache_get(cache_key)
    if cached is not None:
        return cached

    width, height = 1280, 680

    bg_color = (15, 16, 19)
    panel_color = (24, 26, 31)
    row_bg = (19, 21, 26)
    today_bg = (29, 36, 52)
    border_color = (46, 50, 59)
    text_primary = (244, 245, 247)
    text_muted = (156, 163, 175)
    accent = (37, 107, 255)  # #256BFF

    img = Image.new("RGB", (width, height), color=bg_color)
    draw = ImageDraw.Draw(img)

    pad = 28
    draw.rounded_rectangle(
        [pad, pad, width - pad, height - pad],
        radius=26,
        fill=panel_color,
        outline=border_color,
        width=2,
    )

    f_brand = _load_font(21, bold=True)
    f_city = _load_font(40, bold=True)
    f_row = _load_font(25, bold=False)
    f_row_b = _load_font(25, bold=True)

    inner_x = pad + 32
    inner_w = width - (pad + 32) * 2
    y = pad + 26

    draw.ellipse([inner_x, y + 6, inner_x + 13, y + 19], fill=accent)
    header_label = "qırquş · 7-day forecast" if norm == "en" else "qırquş · прогноз на неделю"
    draw.text((inner_x + 22, y), header_label, font=f_brand, fill=text_muted)

    y += 40
    draw.text((inner_x, y), title[:44], font=f_city, fill=text_primary)

    y += 58
    row_h = 58
    row_gap = 8
    right_edge = inner_x + inner_w

    for idx, day in enumerate(days):
        row_y = y + idx * (row_h + row_gap)
        is_today = idx == 0
        draw.rounded_rectangle(
            [inner_x, row_y, right_edge, row_y + row_h],
            radius=14,
            fill=today_bg if is_today else row_bg,
            outline=accent if is_today else border_color,
            width=2 if is_today else 1,
        )

        date_str = _format_weekday_short_date(day.date, norm)
        tmin = round(day.temp_min)
        tmax = round(day.temp_max)
        hi_str = f"{tmax:+d}°" if tmax != 0 else "0°"
        lo_str = f"{tmin:+d}°" if tmin != 0 else "0°"
        range_str = f"{hi_str} / {lo_str}"
        rain_prob = round(day.precipitation_probability_max or 0)
        rain_str = f"{rain_prob}%" if rain_prob > 0 else "—"

        _draw_weather_icon(
            draw,
            x=inner_x + 18,
            y=row_y + 13,
            size=32,
            weather_code=day.weather_code,
            precip_prob=rain_prob,
            color=accent,
        )

        draw.text(
            (inner_x + 64, row_y + 15),
            date_str,
            font=f_row_b,
            fill=text_primary,
        )

        # Температурный диапазон ближе к центру с достаточным воздухом
        draw.text(
            (inner_x + int(inner_w * 0.44), row_y + 15),
            range_str,
            font=f_row_b if is_today else f_row,
            fill=text_primary if is_today else text_muted,
        )

        # Вероятность осадков прижимаем к правому краю карточки
        rain_bbox = draw.textbbox((0, 0), rain_str, font=f_row)
        rain_w = rain_bbox[2] - rain_bbox[0]
        draw.text(
            (right_edge - 24 - rain_w, row_y + 15),
            rain_str,
            font=f_row,
            fill=text_primary if rain_prob >= 50 else text_muted,
        )

    buf = io.BytesIO()
    img.save(buf, format="PNG", optimize=False, compress_level=3)
    data = buf.getvalue()
    _cache_set(cache_key, data)
    return data

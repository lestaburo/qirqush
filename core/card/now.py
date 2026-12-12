from __future__ import annotations

from core.card.config import (
    ACCENT,
    BORDER_COLOR,
    NOW_HEIGHT,
    NOW_PAD,
    NOW_RADIUS,
    NOW_WIDTH,
    TEXT_MUTED,
    TEXT_PRIMARY,
)
from core.card.icons import draw_weather_icon
from core.i18n import normalize_lang
from core.models import Forecast

from core.card.cache import cache_get, cache_set, load_font
from core.card.render import create_card_canvas, draw_card_header, encode_png


def _forecast_lines(norm: str, cur: object, top_item: object | None) -> tuple[str, str, str]:
    feels, wind, hum = round(cur.feels_like), round(cur.wind_speed), round(cur.humidity)
    if norm == "ru":
        tip = f"Рекомендация: {top_item}" if top_item else "Проверь ветер и осадки перед выходом"
        return f"Ощущается как {feels}°", f"Ветер {wind} км/ч · Влажность {hum}%", tip
    tip = f"Tip: {top_item}" if top_item else "Check wind & rain chance before heading out"
    return f"Feels like {feels}°", f"Wind {wind} km/h · Humidity {hum}%", tip


def render_forecast_card(forecast: Forecast, advice: object | None = None, *, lang: str = "en") -> bytes:
    """Сгенерировать минималистичную PNG-карточку прогноза и слоёв."""
    norm = normalize_lang(lang)
    cur, t = forecast.current, forecast.today
    top_item = getattr(advice, "top_item", None) if advice is not None else None
    title = forecast.location.display_name or forecast.location.name
    cache_key = (
        "now_svg_v1", title, norm, cur.weather_code, round(cur.temperature),
        round(cur.feels_like), round(cur.wind_speed), round(cur.humidity),
        round(t.precipitation_probability_max or 0), top_item,
    )
    if (cached := cache_get(cache_key)) is not None:
        return cached

    img, draw = create_card_canvas(NOW_WIDTH, NOW_HEIGHT, NOW_PAD, NOW_RADIUS)
    f_brand, f_city = load_font(22, bold=True), load_font(44, bold=True)
    f_sub, f_temp, f_body = load_font(24), load_font(124, bold=True), load_font(26)
    inner_x = NOW_PAD + 40
    y = draw_card_header(draw, inner_x, NOW_PAD + 34, 14, "qırquş · forecast", title, f_brand, f_city, 38) + 72

    draw_weather_icon(draw, inner_x, y + 18, 88, cur.weather_code, t.precipitation_probability_max, ACCENT)
    draw.text((inner_x + 110, y), f"{round(cur.temperature)}°", font=f_temp, fill=TEXT_PRIMARY)

    feels_line, wind_line, layer_line = _forecast_lines(norm, cur, top_item)
    draw.text((inner_x + 382, y + 22), feels_line, font=f_sub, fill=TEXT_PRIMARY)
    draw.text((inner_x + 382, y + 64), wind_line, font=f_sub, fill=TEXT_MUTED)

    div_y = NOW_HEIGHT - NOW_PAD - 112
    draw.line([(inner_x, div_y), (NOW_WIDTH - NOW_PAD - 40, div_y)], fill=BORDER_COLOR, width=2)
    draw.text((inner_x, div_y + 24), layer_line[:66], font=f_body, fill=TEXT_PRIMARY)

    data = encode_png(img)
    cache_set(cache_key, data)
    return data
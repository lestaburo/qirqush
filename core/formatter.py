from datetime import UTC, date, datetime
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from core.i18n import (
    MONTHS_I18N,
    WEATHER_CODES_I18N,
    WEEKDAYS_I18N,
    WIND_DIRS_I18N,
    normalize_lang,
)

from .insights import get_insights
from .models import Forecast
from .outfit import OutfitAdvice, build_outfit_advice

_WEEKDAYS_SHORT_RU = ["пн", "вт", "ср", "чт", "пт", "сб", "вс"]
_WEEKDAYS_SHORT_EN = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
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


def local_now(tz_name: str | None = None, *, default_tz: str = "UTC") -> datetime:
    """Вернуть текущее время в указанном часовом поясе без изменения времени сервера."""
    utc_now = datetime.now(UTC)
    for candidate in (tz_name, default_tz, "UTC"):
        if not candidate:
            continue
        try:
            return utc_now.astimezone(ZoneInfo(candidate))
        except ZoneInfoNotFoundError:
            continue
    return utc_now


WEATHER_EMOJI: dict[int, str] = {
    0: "☀️",
    1: "🌤",
    2: "⛅️",
    3: "☁️",
    45: "🌫",
    48: "🌫",
    51: "🌦",
    53: "🌦",
    55: "🌧",
    61: "🌧",
    63: "🌧",
    65: "🌧",
    71: "🌨",
    73: "🌨",
    75: "❄️",
    77: "🌨",
    80: "🌦",
    81: "🌧",
    82: "⛈",
    85: "🌨",
    86: "❄️",
    95: "⛈",
    96: "⛈",
    99: "⛈",
}


def _wind_dir(deg: float | None, lang: str) -> str:
    if deg is None:
        return ""
    dirs = WIND_DIRS_I18N.get(normalize_lang(lang), WIND_DIRS_I18N["en"])
    idx = int(((deg % 360) + 22.5) // 45) % 8
    return dirs[idx]


def describe(code: int, lang: str = "en") -> str:
    norm = normalize_lang(lang)
    table = WEATHER_CODES_I18N.get(norm, WEATHER_CODES_I18N["en"])
    fallback = "unknown" if norm == "en" else "неизвестно"
    return table.get(code, fallback)


def emoji(code: int) -> str:
    return WEATHER_EMOJI.get(code, "🌡")


def _short_weekday_and_date(d: date, lang: str) -> str:
    norm = normalize_lang(lang)
    if norm == "ru":
        return f"{_WEEKDAYS_SHORT_RU[d.weekday()]}, {d.day} {_MONTHS_SHORT_RU[d.month - 1]}"
    return f"{_WEEKDAYS_SHORT_EN[d.weekday()]}, {_MONTHS_SHORT_EN[d.month - 1]} {d.day}"


def format_daily_summary(
    f: Forecast,
    outfit: OutfitAdvice | None = None,
    lang: str = "en",
) -> str:
    norm = normalize_lang(lang)
    cur = f.current
    t = f.today
    advice = outfit or build_outfit_advice(f, lang=norm)

    weekdays = WEEKDAYS_I18N.get(norm, WEEKDAYS_I18N["en"])
    months = MONTHS_I18N.get(norm, MONTHS_I18N["en"])

    tz_name = f.location.timezone or (
        cur.time.tzinfo.key if hasattr(cur.time.tzinfo, "key") else None
    )
    now = local_now(tz_name)

    header_date = f"{weekdays[now.weekday()]}, {now.day} {months[now.month - 1]}"

    lines: list[str] = []
    lines.append(f"{emoji(cur.weather_code)} <b>{f.location.display_name}</b>")
    lines.append(f"{header_date} · {now.strftime('%H:%M')}")
    lines.append("")

    wdir = _wind_dir(cur.wind_direction, norm)
    if norm == "ru":
        lines.append(f"Сейчас: <b>{cur.temperature:+.0f}°</b> (ощущается {cur.feels_like:+.0f}°)")
        details = [describe(cur.weather_code, norm).capitalize()]
        if cur.wind_speed:
            details.append(f"ветер {cur.wind_speed:.0f} км/ч {wdir}".strip())
        if cur.humidity:
            details.append(f"влажность {cur.humidity}%")
        lines.append(" · ".join(details))
        lines.append("")
        lines.append(f"📊 Днём: {t.temp_min:+.0f}…{t.temp_max:+.0f}°")
        if t.precipitation_probability_max:
            mm = f" ({t.precipitation_sum:.1f} мм)" if t.precipitation_sum >= 0.1 else ""
            lines.append(f"💧 Осадки: {t.precipitation_probability_max}%{mm}")
        if t.sunrise and t.sunset:
            lines.append(
                f"🌅 Восход {t.sunrise.strftime('%H:%M')} · 🌇 Закат {t.sunset.strftime('%H:%M')}"
            )
        insights = get_insights(f)
        if insights:
            lines.append("")
            lines.append("💡 Что важно знать:")
            lines.extend(f"• {msg}" for msg in insights)
    else:
        lines.append(f"Now: <b>{cur.temperature:+.0f}°</b> (feels like {cur.feels_like:+.0f}°)")
        details = [describe(cur.weather_code, norm).capitalize()]
        if cur.wind_speed:
            details.append(f"wind {cur.wind_speed:.0f} km/h {wdir}".strip())
        if cur.humidity:
            details.append(f"humidity {cur.humidity}%")
        lines.append(" · ".join(details))
        lines.append("")
        lines.append(f"📊 Day: {t.temp_min:+.0f}…{t.temp_max:+.0f}°")
        if t.precipitation_probability_max:
            mm = f" ({t.precipitation_sum:.1f} mm)" if t.precipitation_sum >= 0.1 else ""
            lines.append(f"💧 Precip: {t.precipitation_probability_max}%{mm}")
        if t.sunrise and t.sunset:
            lines.append(
                f"🌅 Sunrise {t.sunrise.strftime('%H:%M')} · 🌇 Sunset {t.sunset.strftime('%H:%M')}"
            )
        insights = get_insights(f)
        if insights:
            lines.append("")
            lines.append("💡 Worth noting:")
            lines.extend(f"• {msg}" for msg in insights)

    lines.append("")
    lines.append(f"🧥 {advice.top_line}")
    lines.append(advice.footwear_line)
    if advice.extras:
        lines.append(" · ".join(advice.extras))

    return "\n".join(lines)


def format_week(f: Forecast, lang: str = "en") -> str:
    norm = normalize_lang(lang)
    lines: list[str] = []

    for d in (f.daily or [])[:7]:
        label = _short_weekday_and_date(d.date, norm)
        e = emoji(d.weather_code)
        cond = describe(d.weather_code, norm)
        hi = f"{d.temp_max:+.0f}°"
        lo = f"{d.temp_min:+.0f}°"
        prob = round(d.precipitation_probability_max or 0)
        prob_part = f" · 💧 {prob}%" if prob > 0 else ""
        cond_part = f" — {cond.capitalize()}" if cond else ""
        lines.append(f"{e} <b>{label}</b> · {hi} / {lo}{prob_part}{cond_part}")

    return "\n\n".join(lines)

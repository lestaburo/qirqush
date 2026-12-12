from __future__ import annotations

from datetime import date

from core.locales import en as _en
from core.locales import ru as _ru

SUPPORTED_LANGS = ("en", "ru")

WEATHER_CODES_I18N: dict[str, dict[int, str]] = {
    "en": _en.WEATHER_CODES,
    "ru": _ru.WEATHER_CODES,
}

WEEKDAYS_I18N: dict[str, list[str]] = {
    "en": _en.WEEKDAYS,
    "ru": _ru.WEEKDAYS,
}

MONTHS_I18N: dict[str, list[str]] = {
    "en": _en.MONTHS,
    "ru": _ru.MONTHS,
}

WIND_DIRS_I18N: dict[str, list[str]] = {
    "en": _en.WIND_DIRS,
    "ru": _ru.WIND_DIRS,
}

BOT_STRINGS: dict[str, dict[str, str]] = {
    "en": _en.STRINGS,
    "ru": _ru.STRINGS,
}


def normalize_lang(lang: str | None) -> str:
    if not lang:
        return "en"
    code = lang.strip().lower()[:2]
    return code if code in SUPPORTED_LANGS else "en"


def tr(lang: str | None, key: str, **kwargs: object) -> str:
    norm = normalize_lang(lang)
    template = (
        BOT_STRINGS.get(norm, BOT_STRINGS["en"]).get(key) or BOT_STRINGS["en"].get(key) or key
    )
    return template.format(**kwargs) if kwargs else template


def format_short_date(d: date, lang: str) -> str:
    norm = normalize_lang(lang)
    wd = WEEKDAYS_I18N[norm][d.weekday()]
    mon = MONTHS_I18N[norm][d.month - 1]
    if norm == "ru":
        return f"{wd.lower()}, {d.day} {mon}"
    return f"{wd}, {mon} {d.day}"

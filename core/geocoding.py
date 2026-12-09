import re

import httpx

from .models import Location

GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"

_HAS_CYRILLIC = re.compile(r"[а-яА-ЯёЁ]")

_CITY_ALIASES: dict[str, tuple[str, str | None]] = {
    "баку": ("Baku", "AZ"),
    "baku": ("Baku", "AZ"),
    "баку, азербайджан": ("Baku", "AZ"),
    "baku, azerbaijan": ("Baku", "AZ"),
    "москва": ("Moscow", "RU"),
    "moscow": ("Moscow", "RU"),
    "барселона": ("Barcelona", "ES"),
    "barcelona": ("Barcelona", "ES"),
    "ялта": ("Yalta", None),
    "yalta": ("Yalta", None),
}


async def _search_open_meteo(name: str, *, count: int, language: str) -> list[dict]:
    params = {
        "name": name,
        "count": count,
        "language": language,
        "format": "json",
    }
    async with httpx.AsyncClient(timeout=10) as client:
        r = await client.get(GEOCODING_URL, params=params)
        r.raise_for_status()
        data = r.json()
    return data.get("results") or []


async def geocode(city: str, *, language: str = "en") -> Location | None:
    """Найти координаты города и вернуть название на запрошенном языке."""
    raw_query = (city or "").strip()
    if not raw_query:
        return None

    target_lang = "ru" if str(language or "").lower().startswith("ru") else "en"
    fallback_lang = "en" if target_lang == "ru" else "ru"

    alias_query, preferred_cc = _CITY_ALIASES.get(raw_query.lower(), (raw_query, None))
    search_name = alias_query if target_lang == "en" else raw_query
    count = 10 if preferred_cc else 5

    results = await _search_open_meteo(search_name, count=count, language=target_lang)
    if not results and search_name != raw_query:
        results = await _search_open_meteo(raw_query, count=count, language=target_lang)
    if not results:
        results = await _search_open_meteo(alias_query, count=count, language=fallback_lang)

    if not results:
        return None

    def _rank(item: dict) -> tuple[int, int]:
        cc = str(item.get("country_code") or "").upper()
        cc_match = 1 if (preferred_cc and cc == preferred_cc) else 0
        pop = int(item.get("population") or 0)
        return (cc_match, pop)

    top = max(results, key=_rank)
    country = top.get("country", "")
    if str(top.get("country_code") or "").upper() == "AZ" and not country:
        country = "Azerbaijan" if target_lang == "en" else "Азербайджан"

    return Location(
        name=top["name"],
        country=country,
        latitude=top["latitude"],
        longitude=top["longitude"],
        timezone=top.get("timezone", "UTC"),
    )

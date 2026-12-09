"""Инструменты, доступные LLM через function calling."""

import json

from sqlalchemy import select

from core.i18n import normalize_lang
from core.weather import get_forecast
from db.base import SessionLocal
from db.models import OutfitLog, User


def _parse_wardrobe(raw: str | None) -> list[str]:
    if not raw:
        return []
    try:
        data = json.loads(raw)
        if isinstance(data, list):
            return [str(x).strip() for x in data if str(x).strip()]
    except Exception:
        pass
    return [part.strip() for part in raw.split("|") if part.strip()]


async def get_weather(city: str, days: int = 1, lang: str = "en") -> dict:
    """Получить актуальный прогноз погоды, почасовой разрез и данные за вчера для города."""
    days = max(1, min(days, 7))
    norm_lang = normalize_lang(lang)
    forecast = await get_forecast(city, days=days, language=norm_lang)
    if forecast is None:
        return {"error": f"Город '{city}' не найден"}

    yesterday_payload = None
    if forecast.yesterday is not None:
        y = forecast.yesterday
        yesterday_payload = {
            "date": y.date.isoformat(),
            "temp_min": y.temp_min,
            "temp_max": y.temp_max,
            "feels_like_min": y.feels_like_min,
            "feels_like_max": y.feels_like_max,
            "precipitation_sum": y.precipitation_sum,
            "weather_code": y.weather_code,
        }

    hourly_payload = [
        {
            "time": pt.time.isoformat(timespec="minutes"),
            "temp": pt.temperature,
            "feels_like": pt.feels_like,
            "precip_prob": pt.precipitation_probability,
            "wind_speed": pt.wind_speed,
            "weather_code": pt.weather_code,
        }
        for pt in (forecast.hourly or [])[:48]
    ]

    return {
        "city": forecast.location.display_name,
        "timezone": forecast.location.timezone,
        "current_time": forecast.current.time.isoformat(timespec="minutes"),
        "current": {
            "temp": forecast.current.temperature,
            "feels_like": forecast.current.feels_like,
            "humidity": forecast.current.humidity,
            "wind_speed": forecast.current.wind_speed,
            "weather_code": forecast.current.weather_code,
        },
        "today": {
            "date": forecast.today.date.isoformat(),
            "temp_min": forecast.today.temp_min,
            "temp_max": forecast.today.temp_max,
            "feels_like_min": forecast.today.feels_like_min,
            "feels_like_max": forecast.today.feels_like_max,
            "precipitation_probability": forecast.today.precipitation_probability_max,
            "precipitation_sum": forecast.today.precipitation_sum,
            "wind_gusts_max": forecast.today.wind_gusts_max,
            "uv_index_max": forecast.today.uv_index_max,
        },
        "yesterday": yesterday_payload,
        "hourly": hourly_payload,
        "daily": [
            {
                "date": d.date.isoformat(),
                "temp_min": d.temp_min,
                "temp_max": d.temp_max,
                "feels_like_min": d.feels_like_min,
                "feels_like_max": d.feels_like_max,
                "weather_code": d.weather_code,
                "precipitation_probability": d.precipitation_probability_max,
            }
            for d in forecast.daily
        ],
    }


async def get_outfit_history(tg_id: int, limit: int = 5) -> dict:
    """Получить последние рекомендации по одежде, оценки пользователя и запомненный гардероб."""
    limit = max(1, min(limit, 10))
    async with SessionLocal() as session:
        user = await session.scalar(select(User).where(User.tg_id == tg_id))
        if user is None:
            return {"wardrobe": [], "history": []}

        logs = (
            await session.scalars(
                select(OutfitLog)
                .where(OutfitLog.user_id == user.id, OutfitLog.feedback.is_not(None))
                .order_by(OutfitLog.created_at.desc())
                .limit(limit)
            )
        ).all()

        return {
            "city": user.city,
            "wardrobe": _parse_wardrobe(getattr(user, "wardrobe_items", None)),
            "history": [
                {
                    "city": item.city,
                    "feels_like": item.feels_like,
                    "temp_max": item.temp_max,
                    "recommended_top": item.recommended_top,
                    "feedback": item.feedback,
                }
                for item in logs
            ],
        }

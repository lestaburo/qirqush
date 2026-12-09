from datetime import date, datetime

import httpx

from .geocoding import geocode
from .models import DailyForecast, Forecast, HourlyPoint, Location

FORECAST_URL = "https://api.open-meteo.com/v1/forecast"

HOURLY_FIELDS = [
    "temperature_2m",
    "apparent_temperature",
    "relative_humidity_2m",
    "precipitation",
    "precipitation_probability",
    "wind_speed_10m",
    "wind_gusts_10m",
    "wind_direction_10m",
    "uv_index",
    "is_day",
    "weather_code",
]

DAILY_FIELDS = [
    "temperature_2m_min",
    "temperature_2m_max",
    "apparent_temperature_min",
    "apparent_temperature_max",
    "precipitation_sum",
    "precipitation_probability_max",
    "wind_speed_10m_max",
    "wind_gusts_10m_max",
    "uv_index_max",
    "sunrise",
    "sunset",
    "weather_code",
]


def _parse_hourly(h: dict, i: int) -> HourlyPoint:
    return HourlyPoint(
        time=datetime.fromisoformat(h["time"][i]),
        temperature=h["temperature_2m"][i],
        feels_like=h["apparent_temperature"][i],
        humidity=h["relative_humidity_2m"][i] or 0,
        precipitation=h["precipitation"][i] or 0.0,
        precipitation_probability=h["precipitation_probability"][i] or 0,
        wind_speed=h["wind_speed_10m"][i] or 0.0,
        wind_gusts=h["wind_gusts_10m"][i] or 0.0,
        wind_direction=h["wind_direction_10m"][i] or 0,
        uv_index=h["uv_index"][i] or 0.0,
        is_day=bool(h["is_day"][i]),
        weather_code=h["weather_code"][i],
    )


def _parse_daily(d: dict, i: int) -> DailyForecast:
    sunrise_raw = d["sunrise"][i]
    sunset_raw = d["sunset"][i]
    return DailyForecast(
        date=datetime.fromisoformat(d["time"][i]).date(),
        temp_min=d["temperature_2m_min"][i],
        temp_max=d["temperature_2m_max"][i],
        feels_like_min=d["apparent_temperature_min"][i],
        feels_like_max=d["apparent_temperature_max"][i],
        precipitation_sum=d["precipitation_sum"][i] or 0.0,
        precipitation_probability_max=d["precipitation_probability_max"][i] or 0,
        wind_speed_max=d["wind_speed_10m_max"][i] or 0.0,
        wind_gusts_max=d["wind_gusts_10m_max"][i] or 0.0,
        uv_index_max=d["uv_index_max"][i] or 0.0,
        sunrise=datetime.fromisoformat(sunrise_raw) if sunrise_raw else None,
        sunset=datetime.fromisoformat(sunset_raw) if sunset_raw else None,
        weather_code=d["weather_code"][i],
    )


async def fetch_forecast(location: Location, *, days: int = 7) -> Forecast:
    params = {
        "latitude": location.latitude,
        "longitude": location.longitude,
        "hourly": ",".join(HOURLY_FIELDS),
        "daily": ",".join(DAILY_FIELDS),
        "current": "temperature_2m,apparent_temperature,relative_humidity_2m,"
        "precipitation,wind_speed_10m,wind_gusts_10m,wind_direction_10m,"
        "uv_index,is_day,weather_code",
        "timezone": location.timezone,
        "forecast_days": days,
        "past_days": 1,  # ← вчерашний день для сравнения
    }
    async with httpx.AsyncClient(timeout=15) as client:
        r = await client.get(FORECAST_URL, params=params)
        r.raise_for_status()
        data = r.json()

    # current
    cur = data["current"]
    current = HourlyPoint(
        time=datetime.fromisoformat(cur["time"]),
        temperature=cur["temperature_2m"],
        feels_like=cur["apparent_temperature"],
        humidity=cur.get("relative_humidity_2m") or 0,
        precipitation=cur.get("precipitation") or 0.0,
        precipitation_probability=0,  # берём из hourly при желании
        wind_speed=cur.get("wind_speed_10m") or 0.0,
        wind_gusts=cur.get("wind_gusts_10m") or 0.0,
        wind_direction=cur.get("wind_direction_10m") or 0,
        uv_index=cur.get("uv_index") or 0.0,
        is_day=bool(cur.get("is_day", 1)),
        weather_code=cur["weather_code"],
    )

    h = data["hourly"]
    hourly = [_parse_hourly(h, i) for i in range(len(h["time"]))]

    d = data["daily"]
    daily = [_parse_daily(d, i) for i in range(len(d["time"]))]

    # Разделяем на yesterday/today/tomorrow по дате
    today_date = (
        date.today()
        if not daily
        else max(
            (dp.date for dp in daily if dp.date <= date.today()),
            default=daily[0].date,
        )
    )
    # Надёжнее: берём дату из current
    today_date = current.time.date()

    yesterday = next((dp for dp in daily if dp.date == today_date - _one_day()), None)
    today = next((dp for dp in daily if dp.date == today_date), daily[0])
    tomorrow = next((dp for dp in daily if dp.date == today_date + _one_day()), None)

    return Forecast(
        location=location,
        current=current,
        yesterday=yesterday,
        today=today,
        tomorrow=tomorrow,
        hourly=hourly,
        daily=[dp for dp in daily if dp.date >= today_date],
    )


def _one_day():
    from datetime import timedelta

    return timedelta(days=1)


async def get_forecast(
    city: str,
    *,
    days: int = 7,
    language: str = "en",
) -> Forecast | None:
    loc = await geocode(city, language=language)
    if loc is None:
        return None
    return await fetch_forecast(loc, days=days)

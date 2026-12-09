from datetime import date, datetime, time, timedelta
from zoneinfo import ZoneInfo

from core.insights import get_insights, wind_direction_label
from core.models import DailyForecast, Forecast, HourlyPoint, Location
from core.outfit import build_outfit_advice


def _make_daily(
    day: date,
    *,
    temp_min: float = 10.0,
    temp_max: float = 18.0,
    precipitation_sum: float = 0.0,
    precipitation_probability_max: int = 10,
    wind_speed_max: float = 12.0,
    wind_gusts_max: float = 20.0,
    uv_index_max: float = 3.0,
    weather_code: int = 0,
) -> DailyForecast:
    tz = ZoneInfo("Asia/Baku")
    return DailyForecast(
        date=day,
        temp_min=temp_min,
        temp_max=temp_max,
        feels_like_min=temp_min - 1.0,
        feels_like_max=temp_max,
        precipitation_sum=precipitation_sum,
        precipitation_probability_max=precipitation_probability_max,
        wind_speed_max=wind_speed_max,
        wind_gusts_max=wind_gusts_max,
        uv_index_max=uv_index_max,
        sunrise=datetime.combine(day, time(7, 0), tzinfo=tz),
        sunset=datetime.combine(day, time(18, 0), tzinfo=tz),
        weather_code=weather_code,
    )


def _make_hour(
    dt: datetime,
    *,
    temp: float = 16.0,
    feels_like: float | None = None,
    precipitation: float = 0.0,
    precipitation_probability: int = 10,
    wind_speed: float = 10.0,
    weather_code: int = 0,
) -> HourlyPoint:
    return HourlyPoint(
        time=dt,
        temperature=temp,
        feels_like=temp if feels_like is None else feels_like,
        humidity=55,
        precipitation=precipitation,
        precipitation_probability=precipitation_probability,
        wind_speed=wind_speed,
        wind_gusts=wind_speed + 5.0,
        wind_direction=180,
        uv_index=2.0,
        is_day=6 <= dt.hour < 20,
        weather_code=weather_code,
    )


def _make_forecast(
    *,
    today_day: date = date(2026, 12, 9),
    today: DailyForecast | None = None,
    yesterday: DailyForecast | None = None,
    tomorrow: DailyForecast | None = None,
    hourly: list[HourlyPoint] | None = None,
    current: HourlyPoint | None = None,
) -> Forecast:
    loc = Location(
        name="Baku",
        country="Azerbaijan",
        latitude=40.4093,
        longitude=49.8671,
        timezone="Asia/Baku",
    )
    today_obj = today or _make_daily(today_day)
    current_obj = current or _make_hour(
        datetime.combine(today_day, time(10, 0)),
        temp=today_obj.temp_max,
        feels_like=today_obj.temp_max,
        weather_code=today_obj.weather_code,
    )
    return Forecast(
        location=loc,
        current=current_obj,
        yesterday=yesterday,
        today=today_obj,
        tomorrow=tomorrow,
        hourly=hourly or [],
        daily=[],
    )


def test_outfit_rain_adds_waterproof_shoes_and_umbrella() -> None:
    forecast = _make_forecast(
        today=_make_daily(
            date(2026, 12, 9),
            temp_min=9.0,
            temp_max=14.0,
            precipitation_sum=4.0,
            precipitation_probability_max=80,
            weather_code=61,
        )
    )

    advice = build_outfit_advice(forecast, lang="ru")

    assert "водонепроницаемую обувь" in advice.footwear_line
    assert any("зонт" in item.lower() for item in advice.extras)


def test_outfit_comfort_offset_and_hot_feedback_shifts_lighter() -> None:
    forecast = _make_forecast(today=_make_daily(date(2026, 12, 9), temp_min=10.0, temp_max=16.0))

    baseline = build_outfit_advice(forecast, comfort_offset=0, lang="en")
    adjusted = build_outfit_advice(
        forecast,
        comfort_offset=0,
        last_feedback=(baseline.top_item, "hot"),
        lang="en",
    )

    assert baseline.top_item == "light jacket or chunky knit"
    assert adjusted.top_item == "tee and a light evening layer"


def test_insights_detects_evening_rain_and_temp_drop_tomorrow() -> None:
    day = date(2026, 12, 9)
    hourly = [
        _make_hour(datetime.combine(day, time(9, 0)), precipitation_probability=5),
        _make_hour(datetime.combine(day, time(12, 0)), precipitation_probability=10),
        _make_hour(datetime.combine(day, time(19, 0)), precipitation_probability=75),
        _make_hour(datetime.combine(day, time(21, 0)), precipitation_probability=80),
    ]
    forecast = _make_forecast(
        today_day=day,
        today=_make_daily(day, temp_min=10.0, temp_max=18.0),
        tomorrow=_make_daily(day + timedelta(days=1), temp_min=4.0, temp_max=10.0),
        hourly=hourly,
    )

    insights = get_insights(forecast)

    assert any("19:00" in item and "зонт" in item for item in insights)
    assert any("холоднее" in item for item in insights)


def test_wind_direction_label_wraps_around_360() -> None:
    assert wind_direction_label(0) == "С"
    assert wind_direction_label(360) == "С"
    assert wind_direction_label(90) == "В"
    assert wind_direction_label(180) == "Ю"


def test_outfit_freezing_snow_adds_winter_gear() -> None:
    forecast = _make_forecast(
        today=_make_daily(
            date(2026, 12, 9),
            temp_min=-8.0,
            temp_max=-2.0,
            precipitation_sum=3.0,
            precipitation_probability_max=70,
            weather_code=71,
        )
    )

    advice = build_outfit_advice(forecast, lang="ru")

    assert advice.top_item == "зимняя куртка"
    assert "нескользящей подошвой" in advice.footwear_line
    assert any("шапка и перчатки" in item.lower() for item in advice.extras)


def test_insights_detects_wide_daily_temp_swing() -> None:
    day = date(2026, 12, 9)
    forecast = _make_forecast(
        today_day=day,
        today=_make_daily(day, temp_min=6.0, temp_max=18.0),
    )

    insights = get_insights(forecast)

    assert any("перепад температуры" in item for item in insights)

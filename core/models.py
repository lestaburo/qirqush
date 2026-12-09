from dataclasses import dataclass, field
from datetime import date, datetime


@dataclass(frozen=True)
class Location:
    name: str
    country: str
    latitude: float
    longitude: float
    timezone: str

    @property
    def display_name(self) -> str:
        return f"{self.name}, {self.country}" if self.country else self.name


@dataclass(frozen=True)
class HourlyPoint:
    time: datetime
    temperature: float
    feels_like: float
    humidity: int
    precipitation: float
    precipitation_probability: int
    wind_speed: float
    wind_gusts: float
    wind_direction: int
    uv_index: float
    is_day: bool
    weather_code: int


@dataclass(frozen=True)
class DailyForecast:
    date: date
    temp_min: float
    temp_max: float
    feels_like_min: float
    feels_like_max: float
    precipitation_sum: float
    precipitation_probability_max: int
    wind_speed_max: float
    wind_gusts_max: float
    uv_index_max: float
    sunrise: datetime | None
    sunset: datetime | None
    weather_code: int


@dataclass(frozen=True)
class Forecast:
    location: Location
    current: HourlyPoint
    yesterday: DailyForecast | None
    today: DailyForecast
    tomorrow: DailyForecast | None
    hourly: list[HourlyPoint] = field(default_factory=list)
    daily: list[DailyForecast] = field(default_factory=list)

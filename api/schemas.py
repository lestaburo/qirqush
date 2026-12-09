from typing import Literal

from pydantic import BaseModel, Field


class UserProfileOut(BaseModel):
    tg_id: int
    language: str = "en"
    city: str | None = None
    notify_enabled: bool = False
    notify_time: str | None = None
    evening_feedback_enabled: bool = False
    comfort_offset: int = 0


class UserSettingsIn(BaseModel):
    language: Literal["en", "ru"] | None = None
    city: str | None = Field(default=None, min_length=1, max_length=120)
    notify_enabled: bool | None = None
    notify_time: str | None = Field(default=None, pattern=r"^\d{2}:\d{2}$")
    evening_feedback_enabled: bool | None = None


class OutfitAdviceOut(BaseModel):
    top_item: str
    layers: list[str]
    summary: str


class NowWeatherOut(BaseModel):
    city: str
    temperature: float
    feels_like: float
    wind_speed: float | None = None
    precipitation_prob: int | None = None
    condition: str
    log_id: int | None = None
    outfit: OutfitAdviceOut


class DayForecastOut(BaseModel):
    date: str
    temp_min: float
    temp_max: float
    precipitation_prob: int | None = None
    condition: str


class WeekWeatherOut(BaseModel):
    city: str
    days: list[DayForecastOut]


class FeedbackIn(BaseModel):
    log_id: int
    feedback: Literal["cold", "ok", "hot"]


class BugReportIn(BaseModel):
    message: str = Field(min_length=3, max_length=2000)


class AskIn(BaseModel):
    question: str = Field(min_length=2, max_length=1000)


class AskOut(BaseModel):
    answer: str

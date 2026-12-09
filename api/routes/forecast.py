import re

import httpx
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from ai.agent import ask as ai_ask
from api.auth import TelegramAuthUser, get_current_tg_user
from api.schemas import (
    AskIn,
    AskOut,
    DayForecastOut,
    FeedbackIn,
    NowWeatherOut,
    OutfitAdviceOut,
    WeekWeatherOut,
)
from core.formatter import describe
from core.geocoding import geocode
from core.i18n import normalize_lang
from core.outfit import build_outfit_advice
from core.weather import get_forecast
from db.base import SessionLocal
from db.crud import (
    apply_outfit_feedback,
    create_outfit_log,
    get_or_create_user,
    get_similar_feedback,
)

_CYRILLIC_RE = re.compile(r"[а-яА-ЯёЁ]")
_EN_CITY_FALLBACK = {
    "баку": "Baku, Azerbaijan",
    "баку, азербайджан": "Baku, Azerbaijan",
    "москва": "Moscow, Russia",
    "москва, россия": "Moscow, Russia",
    "барселона": "Barcelona, Spain",
    "барселона, испания": "Barcelona, Spain",
}


async def _resolve_city_name(forecast: object, fallback_city: str, lang: str) -> str:
    loc = getattr(forecast, "location", None)
    raw_name = (
        getattr(loc, "display_name", None) or getattr(loc, "name", None) or fallback_city or ""
    ).strip()
    if not raw_name:
        return fallback_city

    if lang == "en" and _CYRILLIC_RE.search(raw_name):
        base_query = (getattr(loc, "name", None) or fallback_city or raw_name).split(",")[0].strip()
        try:
            en_loc = await geocode(base_query, language="en")
            if en_loc:
                en_disp = (en_loc.display_name or en_loc.name or "").strip()
                if en_disp and not _CYRILLIC_RE.search(en_disp):
                    return en_disp
        except Exception:
            pass

        mapped = _EN_CITY_FALLBACK.get(raw_name.lower()) or _EN_CITY_FALLBACK.get(
            base_query.lower()
        )
        if mapped:
            return mapped

    return raw_name


router = APIRouter(prefix="/api", tags=["weather"])


async def get_db():
    async with SessionLocal() as session:
        yield session


def _unique_layers(items: list[str | None]) -> list[str]:
    seen: set[str] = set()
    result: list[str] = []
    for raw in items:
        if not raw:
            continue
        cleaned = raw.strip()
        if not cleaned:
            continue
        key = cleaned.casefold()
        if key in seen:
            continue
        seen.add(key)
        result.append(cleaned)
    return result


def _condition_label(obj: object, lang: str) -> str:
    code = getattr(obj, "weather_code", None)
    if isinstance(code, int):
        label = describe(code, lang)
        if label:
            return label.capitalize()
    raw_cond = getattr(obj, "condition", None) or getattr(obj, "weather_description", None) or ""
    if raw_cond:
        return str(raw_cond).capitalize()
    return "Weather" if lang == "en" else "Погода"


@router.get("/weather/now", response_model=NowWeatherOut)
async def weather_now(
    tg_user: TelegramAuthUser = Depends(get_current_tg_user),
    session: AsyncSession = Depends(get_db),
) -> NowWeatherOut:
    user = await get_or_create_user(session, tg_user.id, None)
    lang = normalize_lang(getattr(user, "language", None))

    if not user.city:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="City is not configured" if lang == "en" else "Город не задан",
        )

    try:
        forecast = await get_forecast(user.city, language=lang)
    except (TimeoutError, httpx.HTTPError) as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=(
                "Weather provider unavailable"
                if lang == "en"
                else "Сервис погоды временно недоступен"
            ),
        ) from exc

    if forecast is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Forecast not found" if lang == "en" else "Прогноз не найден",
        )

    comfort_offset = int(getattr(user, "comfort_offset", 0) or 0)
    past_fb = await get_similar_feedback(
        session,
        user_id=user.id,
        target_feels_like=forecast.current.feels_like,
    )
    advice = build_outfit_advice(
        forecast,
        comfort_offset=comfort_offset,
        last_feedback=past_fb,
        lang=lang,
    )

    log_entry = await create_outfit_log(
        session,
        user=user,
        city=getattr(forecast.location, "display_name", None) or user.city,
        feels_like=forecast.current.feels_like,
        temp_max=forecast.today.temp_max,
        recommended_top=advice.top_item,
    )
    await session.commit()

    layers = _unique_layers(
        [
            advice.top_line,
            advice.footwear_line,
            *advice.extras,
        ]
    )
    summary = advice.top_line or advice.top_item

    return NowWeatherOut(
        city=getattr(forecast.location, "display_name", None) or user.city,
        temperature=float(forecast.current.temperature),
        feels_like=float(forecast.current.feels_like),
        wind_speed=getattr(forecast.current, "wind_speed", None),
        precipitation_prob=getattr(forecast.today, "precipitation_probability_max", None),
        condition=_condition_label(forecast.current, lang),
        log_id=getattr(log_entry, "id", None),
        outfit=OutfitAdviceOut(
            top_item=advice.top_item,
            layers=layers,
            summary=summary,
        ),
    )


@router.get("/weather/week", response_model=WeekWeatherOut)
async def weather_week(
    tg_user: TelegramAuthUser = Depends(get_current_tg_user),
    session: AsyncSession = Depends(get_db),
) -> WeekWeatherOut:
    user = await get_or_create_user(session, tg_user.id, None)
    lang = normalize_lang(getattr(user, "language", None))

    if not user.city:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="City is not configured" if lang == "en" else "Город не задан",
        )

    try:
        forecast = await get_forecast(user.city, language=lang)
    except (TimeoutError, httpx.HTTPError) as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=(
                "Weather provider unavailable"
                if lang == "en"
                else "Сервис погоды временно недоступен"
            ),
        ) from exc

    if forecast is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Forecast not found" if lang == "en" else "Прогноз не найден",
        )

    days_raw = getattr(forecast, "days", None) or getattr(forecast, "daily", None) or []
    days_out: list[DayForecastOut] = []
    for d in days_raw[:7]:
        days_out.append(
            DayForecastOut(
                date=str(getattr(d, "date", "")),
                temp_min=float(getattr(d, "temp_min", 0.0)),
                temp_max=float(getattr(d, "temp_max", 0.0)),
                precipitation_prob=getattr(d, "precipitation_probability_max", None),
                condition=_condition_label(d, lang),
            )
        )

    return WeekWeatherOut(
        city=getattr(forecast.location, "display_name", None) or user.city,
        days=days_out,
    )


@router.post("/feedback")
async def send_feedback(
    payload: FeedbackIn,
    tg_user: TelegramAuthUser = Depends(get_current_tg_user),
    session: AsyncSession = Depends(get_db),
) -> dict:
    user = await get_or_create_user(session, tg_user.id, None)
    updated = await apply_outfit_feedback(
        session,
        user_id=user.id,
        log_id=payload.log_id,
        feedback=payload.feedback,
    )
    if updated is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Outfit log not found",
        )
    await session.commit()
    return {"ok": True, "feedback": payload.feedback}


@router.post("/ask", response_model=AskOut)
async def ask_wardrobe_assistant(
    payload: AskIn,
    tg_user: TelegramAuthUser = Depends(get_current_tg_user),
    session: AsyncSession = Depends(get_db),
) -> AskOut:
    user = await get_or_create_user(session, tg_user.id, None)
    await session.commit()
    lang = normalize_lang(getattr(user, "language", None))
    try:
        answer = await ai_ask(
            payload.question.strip(),
            tg_id=tg_user.id,
            city=user.city,
            lang=lang,
        )
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=(
                "AI assistant temporarily unavailable"
                if lang == "en"
                else "Ассистент временно недоступен"
            ),
        ) from exc
    return AskOut(answer=answer)

import logging

import httpx
from aiogram import Router
from aiogram.types import CallbackQuery, InlineKeyboardMarkup
from sqlalchemy.ext.asyncio import AsyncSession

from core.card import render_forecast_card, render_week_card
from core.formatter import format_daily_summary, format_week
from core.i18n import normalize_lang, tr
from core.outfit import build_outfit_advice
from core.weather import get_forecast
from db.crud import create_outfit_log, get_similar_feedback, get_user

from ..keyboards import back_button
from .common import safe_answer, safe_edit, send_or_edit_photo

log = logging.getLogger("bot.weather")
router = Router(name="weather")


async def forecast_now_payload(
    session: AsyncSession,
    tg_id: int,
    city: str,
    lang: str = "en",
) -> tuple[str, bytes | None, tuple | None] | None:
    norm = normalize_lang(lang)
    try:
        forecast = await get_forecast(city)
    except TimeoutError, httpx.HTTPError:
        log.warning("Open-Meteo unavailable in forecast_now for city=%s", city)
        return (tr(norm, "provider_down"), None, None)

    if forecast is None:
        return None

    user = await get_user(session, tg_id)
    comfort_offset = user.comfort_offset if user else 0
    past_fb = (
        await get_similar_feedback(
            session,
            user_id=user.id,
            target_feels_like=forecast.current.feels_like,
        )
        if user
        else None
    )
    advice = build_outfit_advice(
        forecast,
        comfort_offset=comfort_offset,
        last_feedback=past_fb,
        lang=norm,
    )
    if user:
        await create_outfit_log(
            session,
            user=user,
            city=forecast.location.display_name,
            feels_like=forecast.current.feels_like,
            temp_max=forecast.today.temp_max,
            recommended_top=advice.top_item,
        )

    summary = format_daily_summary(forecast, advice, lang=norm)
    cur = forecast.current
    t = forecast.today
    title = forecast.location.display_name or forecast.location.name
    top_item = getattr(advice, "top_item", None)
    cache_key = (
        "card_now",
        title,
        norm,
        cur.weather_code,
        round(cur.temperature),
        round(cur.feels_like),
        round(cur.wind_speed),
        round(cur.humidity),
        round(t.precipitation_probability_max or 0),
        top_item,
    )
    card_bytes: bytes | None = None
    try:
        card_bytes = render_forecast_card(forecast, advice, lang=norm)
    except Exception:
        log.exception("Failed to render forecast card for city=%s", city)

    return (summary, card_bytes, cache_key)


async def forecast_now(
    session: AsyncSession,
    tg_id: int,
    city: str,
    lang: str = "en",
) -> str | None:
    payload = await forecast_now_payload(session, tg_id, city, lang=lang)
    if payload is None:
        return None
    return payload[0]


async def forecast_week(city: str, lang: str = "en") -> str | None:
    norm = normalize_lang(lang)
    try:
        forecast = await get_forecast(city)
    except TimeoutError, httpx.HTTPError:
        log.warning("Open-Meteo unavailable in forecast_week for city=%s", city)
        return tr(norm, "provider_down")

    if forecast is None:
        return None
    return format_week(forecast, lang=norm)


@router.callback_query(lambda c: c.data == "menu:now")
async def on_menu_now(call: CallbackQuery, session: AsyncSession) -> None:
    user = await get_user(session, call.from_user.id)
    lang = normalize_lang(user.language if user else None)
    if user is None or not user.city:
        await safe_answer(call, tr(lang, "need_city_alert"), show_alert=True)
        return

    payload = await forecast_now_payload(session, call.from_user.id, user.city, lang=lang)
    if payload is None:
        await safe_answer(call, tr(lang, "forecast_err_alert"), show_alert=True)
        return

    text, card_bytes, cache_key = payload
    kb = InlineKeyboardMarkup(inline_keyboard=[[back_button(lang)]])

    if card_bytes and cache_key and call.message is not None and len(text) <= 1024:
        try:
            await send_or_edit_photo(
                call,
                cache_key=cache_key,
                caption=text,
                reply_markup=kb,
                filename="qirqush-forecast.png",
                raw_bytes_factory=lambda: card_bytes,
                ttl_sec=180.0,
            )
            await safe_answer(call)
            return
        except Exception:
            log.exception("Failed to send forecast photo, falling back to text")

    await safe_edit(call, text, reply_markup=kb, parse_mode="HTML")
    await safe_answer(call)


@router.callback_query(lambda c: c.data == "menu:week")
async def on_menu_week(call: CallbackQuery, session: AsyncSession) -> None:
    user = await get_user(session, call.from_user.id)
    lang = normalize_lang(user.language if user else None)
    if user is None or not user.city:
        await safe_answer(call, tr(lang, "need_city_alert"), show_alert=True)
        return

    norm = normalize_lang(lang)
    try:
        forecast = await get_forecast(user.city)
    except TimeoutError, httpx.HTTPError:
        log.warning("Open-Meteo unavailable in on_menu_week for city=%s", user.city)
        await safe_edit(
            call,
            tr(norm, "provider_down"),
            reply_markup=InlineKeyboardMarkup(inline_keyboard=[[back_button(lang)]]),
            parse_mode="HTML",
        )
        await safe_answer(call)
        return

    if forecast is None:
        await safe_answer(call, tr(lang, "forecast_err_alert"), show_alert=True)
        return

    text = format_week(forecast, lang=norm)
    kb = InlineKeyboardMarkup(inline_keyboard=[[back_button(lang)]])
    days = (forecast.daily or [])[:7]
    title = forecast.location.display_name or forecast.location.name
    cache_key = (
        "card_week",
        title,
        norm,
        tuple(
            (
                d.date.isoformat(),
                d.weather_code,
                round(d.temp_min),
                round(d.temp_max),
                round(d.precipitation_probability_max or 0),
            )
            for d in days
        ),
    )

    if call.message is not None and len(text) <= 1024:
        try:
            await send_or_edit_photo(
                call,
                cache_key=cache_key,
                caption=text,
                reply_markup=kb,
                filename="qirqush-week.png",
                raw_bytes_factory=lambda: render_week_card(forecast, lang=norm),
                ttl_sec=180.0,
            )
            await safe_answer(call)
            return
        except Exception:
            log.exception("Failed to send week card photo, falling back to text")

    await safe_edit(call, text, reply_markup=kb, parse_mode="HTML")
    await safe_answer(call)

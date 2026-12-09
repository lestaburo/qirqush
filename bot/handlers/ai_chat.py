import logging
import re

from aiogram import F, Router
from aiogram.exceptions import TelegramBadRequest
from aiogram.types import Message
from sqlalchemy.ext.asyncio import AsyncSession

from ai.agent import ask as ai_ask
from core.formatter import format_daily_summary
from core.i18n import normalize_lang, tr
from core.weather import get_forecast
from db.crud import (
    detect_feedback_sentiment,
    extract_garments,
    get_or_create_user,
    record_text_outfit_feedback,
    set_city,
)

from .. import scheduler as notify_scheduler
from .weather import forecast_now

log = logging.getLogger("bot.ai_chat")
router = Router(name="ai_chat")

_GREETINGS = {
    "привет",
    "прив",
    "hi",
    "hello",
    "hey",
    "доброе утро",
    "добрый день",
    "добрый вечер",
}
_OFFTOPIC_MARKERS = (
    "hello world",
    "код",
    "python",
    "питон",
    "javascript",
    "sql",
    "напиши скрипт",
    "напиши функцию",
    "анекдот",
    "стих",
)
_QUESTION_RE = re.compile(
    r"\b(какая|какой|какое|что надеть|прогноз|погода|weather|forecast|what to wear)\b|\?", re.I
)


def _format_feedback_reply(result: dict[str, object], lang: str) -> str | None:
    sentiment = result.get("sentiment")
    added = list(result.get("added_garments") or [])
    if sentiment is None and not added:
        return None

    if lang == "ru":
        parts: list[str] = []
        if sentiment == "cold":
            parts.append(
                "Запомнил, что тебе было прохладно — в следующий раз учту и предложу потеплее."
            )
        elif sentiment == "hot":
            parts.append("Запомнил, что было тепловато — в следующий раз подскажу вариант полегче.")
        elif sentiment == "ok":
            parts.append("Отлично, зафиксировал, что по ощущениям было комфортно.")
        if added:
            parts.append("Добавил в гардероб: " + ", ".join(added) + ".")
        return " ".join(parts)

    parts = []
    if sentiment == "cold":
        parts.append("Got it — noted that it felt cool so I can lean warmer next time.")
    elif sentiment == "hot":
        parts.append("Got it — noted that it felt warm so I can keep things lighter next time.")
    elif sentiment == "ok":
        parts.append("Nice — noted that the comfort level felt just right.")
    if added:
        parts.append("Saved to wardrobe: " + ", ".join(added) + ".")
    return " ".join(parts)


@router.message(F.text & ~F.text.startswith("/"))
async def on_plain_text(message: Message, session: AsyncSession) -> None:
    text = (message.text or "").strip()
    if not text:
        return

    from_user = message.from_user
    tg_id = from_user.id if from_user else message.chat.id
    username = from_user.username if from_user else None

    user = await get_or_create_user(session, tg_id, username)
    lang = normalize_lang(user.language)

    if not user.city:
        forecast = await get_forecast(text, language=lang)
        if forecast is not None:
            await set_city(session, user, forecast.location.name, forecast.location.timezone)
            await session.refresh(user)
            notify_scheduler.schedule_user(user)
            await message.answer(
                tr(lang, "city_remembered", city=forecast.location.display_name),
                parse_mode="HTML",
            )
            await message.answer(format_daily_summary(forecast, lang=lang), parse_mode="HTML")
            return

    if text.lower() in _GREETINGS:
        await message.answer(tr(lang, "greeting"))
        return

    lowered = text[:300].lower()
    if any(marker in lowered for marker in _OFFTOPIC_MARKERS):
        await message.answer(tr(lang, "offtopic"))
        return

    if not _QUESTION_RE.search(text):
        has_sentiment = detect_feedback_sentiment(text) is not None
        has_garments = bool(extract_garments(text))
        if has_sentiment or has_garments:
            fb_result = await record_text_outfit_feedback(session, user=user, text=text)
            reply_msg = _format_feedback_reply(fb_result, lang)
            if reply_msg:
                await message.answer(reply_msg)
                return

    status_msg = await message.answer(tr(lang, "ai_thinking"))
    try:
        reply = await ai_ask(text, tg_id=tg_id, city=user.city, lang=lang)
    except Exception:
        log.exception("AI agent failed for user %s", tg_id)
        fallback = await forecast_now(session, tg_id, user.city, lang=lang)
        fallback_text = (
            f"{tr(lang, 'ai_fallback_prefix')}{fallback}"
            if fallback
            else tr(lang, "ai_fallback_simple")
        )
        try:
            await status_msg.edit_text(fallback_text, parse_mode="HTML")
        except TelegramBadRequest:
            await message.answer(fallback_text, parse_mode="HTML")
        return

    try:
        await status_msg.edit_text(reply)
    except TelegramBadRequest:
        await message.answer(reply)

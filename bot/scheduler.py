import contextlib
import logging
import re
from datetime import time

from aiogram import Bot
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger
from sqlalchemy import select

from core.formatter import format_daily_summary
from core.i18n import normalize_lang
from core.outfit import build_outfit_advice
from core.weather import get_forecast
from db.base import SessionLocal
from db.crud import create_outfit_log, get_latest_unanswered_log, get_similar_feedback
from db.models import User

from .keyboards import evening_feedback_keyboard

log = logging.getLogger(__name__)

_scheduler: AsyncIOScheduler | None = None
_bot: Bot | None = None

_HAS_CYRILLIC = re.compile(r"[а-яА-ЯёЁ]")
_DEFAULT_EVENING_TIME = time(hour=20, minute=30)


def _resolve_geocode_lang(query: str, lang: str | None) -> str:
    if _HAS_CYRILLIC.search(query):
        return "ru"
    return normalize_lang(lang)


def _job_id(tg_id: int) -> str:
    return f"notify:{tg_id}"


def _evening_job_id(tg_id: int) -> str:
    return f"evening:{tg_id}"


async def _send_morning_forecast(tg_id: int) -> None:
    """Джоба для конкретного юзера. Данные тянем из БД, чтобы не держать устаревшие."""
    if _bot is None:
        return

    async with SessionLocal() as session:
        user = await session.scalar(select(User).where(User.tg_id == tg_id))
        if user is None or not user.notify_enabled or not user.city:
            return
        city = user.city
        comfort_offset = user.comfort_offset
        lang = normalize_lang(user.language)

    try:
        forecast = await get_forecast(city, language=lang)
    except Exception:
        log.exception("Failed to fetch forecast for user %s", tg_id)
        return

    if forecast is None:
        log.warning("City %s for user %s not found", city, tg_id)
        return

    async with SessionLocal() as session:
        user = await session.scalar(select(User).where(User.tg_id == tg_id))
        if user is None:
            return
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
        await create_outfit_log(
            session,
            user=user,
            city=forecast.location.display_name,
            feels_like=forecast.current.feels_like,
            temp_max=forecast.today.temp_max,
            recommended_top=advice.top_item,
        )

    try:
        await _bot.send_message(
            tg_id,
            format_daily_summary(forecast, advice, lang=lang),
            parse_mode="HTML",
        )
        log.info("Morning forecast sent to %s (%s)", tg_id, city)
    except Exception:
        log.exception("Failed to send message to user %s", tg_id)


async def _send_evening_feedback(tg_id: int) -> None:
    """Вечерний вопрос о комфорте в предложенной одежде."""
    if _bot is None:
        return

    async with SessionLocal() as session:
        user = await session.scalar(select(User).where(User.tg_id == tg_id))
        if user is None or not user.evening_feedback_enabled:
            return
        lang = normalize_lang(user.language)
        entry = await get_latest_unanswered_log(session, user_id=user.id)
        if entry is None:
            return
        log_id = entry.id
        recommended_top = entry.recommended_top

    if lang == "ru":
        text = (
            f"🌆 Как тебе было сегодня в одежде ({recommended_top})?\n"
            "Можешь нажать кнопку или просто написать текстом — например, что надел и как было по ощущениям."
        )
    else:
        text = (
            f"🌆 How did you feel today in ({recommended_top})?\n"
            "Tap a button or reply in text — e.g. what you wore and if it felt cool, warm, or just right."
        )

    try:
        await _bot.send_message(
            tg_id,
            text,
            reply_markup=evening_feedback_keyboard(log_id, lang=lang),
        )
        log.info("Evening feedback sent to %s (log_id=%s)", tg_id, log_id)
    except Exception:
        log.exception("Failed to send evening feedback to user %s", tg_id)


def schedule_user(user: User) -> None:
    """Поставить/переставить утреннюю и вечернюю задачи для юзера."""
    if _scheduler is None:
        return

    jid = _job_id(user.tg_id)
    ev_jid = _evening_job_id(user.tg_id)
    tz = user.timezone or "UTC"

    if not user.notify_enabled or not user.notify_time or not user.city:
        unschedule_user(user.tg_id)
    else:
        trigger = CronTrigger(
            hour=user.notify_time.hour,
            minute=user.notify_time.minute,
            timezone=tz,
        )
        _scheduler.add_job(
            _send_morning_forecast,
            trigger=trigger,
            args=[user.tg_id],
            id=jid,
            replace_existing=True,
            misfire_grace_time=3600,
        )
        log.info("Scheduled notify for %s at %s (%s)", user.tg_id, user.notify_time, tz)

    if user.evening_feedback_enabled and user.city:
        ev_time = getattr(user, "evening_notify_time", None) or _DEFAULT_EVENING_TIME
        ev_trigger = CronTrigger(
            hour=ev_time.hour,
            minute=ev_time.minute,
            timezone=tz,
        )
        _scheduler.add_job(
            _send_evening_feedback,
            trigger=ev_trigger,
            args=[user.tg_id],
            id=ev_jid,
            replace_existing=True,
            misfire_grace_time=3600,
        )
        log.info("Scheduled evening feedback for %s at %s (%s)", user.tg_id, ev_time, tz)
    else:
        with contextlib.suppress(Exception):
            _scheduler.remove_job(ev_jid)


def unschedule_user(tg_id: int) -> None:
    if _scheduler is None:
        return
    for jid in (_job_id(tg_id), _evening_job_id(tg_id)):
        try:
            _scheduler.remove_job(jid)
            log.info("Removed job %s", jid)
        except Exception:
            pass


async def startup(bot: Bot) -> None:
    """Запустить планировщик и подгрузить задачи всех юзеров из БД."""
    global _scheduler, _bot
    _bot = bot
    _scheduler = AsyncIOScheduler(timezone="UTC")
    _scheduler.start()

    async with SessionLocal() as session:
        users = (await session.scalars(select(User).where(User.city.isnot(None)))).all()

    loaded = 0
    for user in users:
        schedule_user(user)
        if user.notify_enabled and user.notify_time:
            loaded += 1

    log.info("Scheduler started, %d morning job(s) loaded", loaded)


def shutdown() -> None:
    global _scheduler
    if _scheduler:
        _scheduler.shutdown(wait=False)
        _scheduler = None

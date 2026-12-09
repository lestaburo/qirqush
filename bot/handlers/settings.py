import logging
import os
import re

from aiogram import Router
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import BufferedInputFile, CallbackQuery, InlineKeyboardMarkup, Message
from sqlalchemy.ext.asyncio import AsyncSession

from core.i18n import normalize_lang, tr
from core.weather import get_forecast
from db.crud import (
    get_or_create_user,
    set_city,
    set_evening_feedback_enabled,
    set_evening_notify_time,
    set_notify_enabled,
    set_notify_time,
    set_user_language,
)

from .. import scheduler as notify_scheduler
from ..keyboards import back_button, cancel_inline, city_menu, notify_menu, settings_menu
from .common import (
    _LAST_BOT_MSG_BY_CHAT,
    _render_section_card,
    city_text,
    notify_text,
    resolve_section_image,
    safe_answer,
    safe_edit,
    send_or_edit_photo,
)
from .weather import forecast_now

log = logging.getLogger("bot.settings")
router = Router(name="settings")

_TIME_RE = re.compile(r"^([01]\d|2[0-3]):([0-5]\d)$")


class SettingsForm(StatesGroup):
    waiting_for_city = State()
    waiting_for_time = State()
    waiting_for_evening_time = State()


class BugForm(StatesGroup):
    waiting_for_bug = State()


def _bug_target_id() -> int | None:
    for key in ("BUG_REPORT_CHAT_ID", "ADMIN_TG_ID", "DEV_TG_ID"):
        raw = os.getenv(key, "").strip()
        if raw.isdigit():
            return int(raw)
    return None


def _settings_image_factory(lang: str):
    def _build() -> bytes:
        custom_path = resolve_section_image("settings", lang)
        if custom_path is not None:
            return custom_path.read_bytes()
        return _render_section_card("settings", lang)

    return _build


@router.callback_query(lambda c: c.data == "menu:settings")
async def on_menu_settings(call: CallbackQuery, session: AsyncSession, state: FSMContext) -> None:
    await state.clear()
    user = await get_or_create_user(session, call.from_user.id, call.from_user.username)
    await session.commit()
    lang = normalize_lang(user.language)
    await send_or_edit_photo(
        call,
        cache_key=("section", "settings", lang),
        caption=tr(lang, "settings_title"),
        reply_markup=settings_menu(lang),
        filename=f"{lang}_settings.png",
        raw_bytes_factory=_settings_image_factory(lang),
        ttl_sec=3600.0,
    )
    await safe_answer(call)


@router.message(Command("settings"))
async def cmd_settings(message: Message, session: AsyncSession, state: FSMContext) -> None:
    await state.clear()
    lang = "en"
    if message.from_user:
        user = await get_or_create_user(session, message.from_user.id, message.from_user.username)
        await session.commit()
        lang = normalize_lang(user.language)

    title = tr(lang, "settings_title")
    kb = settings_menu(lang)

    try:
        sent = await message.answer_photo(
            photo=BufferedInputFile(
                _settings_image_factory(lang)(), filename=f"{lang}_settings.png"
            ),
            caption=title,
            reply_markup=kb,
            parse_mode="HTML",
        )
        _LAST_BOT_MSG_BY_CHAT[message.chat.id] = sent.message_id
        return
    except Exception:
        pass

    sent = await message.answer(title, reply_markup=kb, parse_mode="HTML")
    _LAST_BOT_MSG_BY_CHAT[message.chat.id] = sent.message_id


@router.callback_query(lambda c: c.data == "menu:lang")
async def on_menu_lang(call: CallbackQuery, session: AsyncSession) -> None:
    user = await get_or_create_user(session, call.from_user.id, call.from_user.username)
    current = normalize_lang(user.language)
    next_lang = "ru" if current == "en" else "en"
    await set_user_language(session, user, next_lang)
    await session.commit()
    await send_or_edit_photo(
        call,
        cache_key=("section", "settings", next_lang),
        caption=tr(next_lang, "settings_title"),
        reply_markup=settings_menu(next_lang),
        filename=f"{next_lang}_settings.png",
        raw_bytes_factory=_settings_image_factory(next_lang),
        ttl_sec=3600.0,
    )
    await safe_answer(call, f"{next_lang.upper()}")


@router.callback_query(lambda c: c.data == "menu:city")
async def on_menu_city(call: CallbackQuery, session: AsyncSession, state: FSMContext) -> None:
    await state.clear()
    user = await get_or_create_user(session, call.from_user.id, call.from_user.username)
    await session.commit()
    lang = normalize_lang(user.language)
    await safe_edit(
        call,
        city_text(user.city, lang),
        reply_markup=city_menu(user.city, lang),
        parse_mode="HTML",
    )
    await safe_answer(call)


@router.callback_query(lambda c: c.data == "menu:notify")
async def on_menu_notify(call: CallbackQuery, session: AsyncSession, state: FSMContext) -> None:
    await state.clear()
    user = await get_or_create_user(session, call.from_user.id, call.from_user.username)
    await session.commit()
    lang = normalize_lang(user.language)
    current_time = user.notify_time.strftime("%H:%M") if user.notify_time else None
    evening_time = (
        user.evening_notify_time.strftime("%H:%M")
        if getattr(user, "evening_notify_time", None)
        else "20:30"
    )
    await safe_edit(
        call,
        notify_text(
            user.notify_enabled,
            current_time,
            user.timezone,
            user.evening_feedback_enabled,
            lang=lang,
        ),
        reply_markup=notify_menu(
            user.notify_enabled,
            current_time,
            evening_time=evening_time,
            evening_enabled=user.evening_feedback_enabled,
            lang=lang,
        ),
        parse_mode="HTML",
    )
    await safe_answer(call)


@router.callback_query(lambda c: c.data == "city:change")
async def on_city_change(call: CallbackQuery, session: AsyncSession, state: FSMContext) -> None:
    user = await get_or_create_user(session, call.from_user.id, call.from_user.username)
    await session.commit()
    lang = normalize_lang(user.language)
    await state.set_state(SettingsForm.waiting_for_city)
    await safe_edit(
        call,
        tr(lang, "city_prompt"),
        reply_markup=cancel_inline(lang),
        parse_mode="HTML",
    )
    await safe_answer(call)


@router.callback_query(lambda c: c.data == "city:now")
async def on_city_now(call: CallbackQuery, session: AsyncSession) -> None:
    user = await get_or_create_user(session, call.from_user.id, call.from_user.username)
    lang = normalize_lang(user.language)
    if not user.city:
        await safe_answer(call, tr(lang, "need_city_alert"), show_alert=True)
        return
    text = await forecast_now(session, call.from_user.id, user.city, lang=lang)
    if text is None:
        await safe_answer(call, tr(lang, "forecast_err_alert"), show_alert=True)
        return

    kb = InlineKeyboardMarkup(inline_keyboard=[[back_button(lang, target="menu:city")]])
    await safe_edit(call, text, reply_markup=kb, parse_mode="HTML")
    await safe_answer(call)


@router.message(SettingsForm.waiting_for_city)
async def on_city_input(message: Message, session: AsyncSession, state: FSMContext) -> None:
    from_user = message.from_user
    tg_id = from_user.id if from_user else message.chat.id
    username = from_user.username if from_user else None
    user = await get_or_create_user(session, tg_id, username)
    lang = normalize_lang(user.language)

    query = (message.text or "").strip()
    if not query or query.startswith("/"):
        await message.answer(
            tr(lang, "city_invalid_name"),
            reply_markup=cancel_inline(lang),
            parse_mode="HTML",
        )
        return

    if query.lower() in {"cancel", "отмена", "выход"}:
        await state.clear()
        await message.answer(
            tr(lang, "cancelled"),
            reply_markup=city_menu(user.city, lang),
            parse_mode="HTML",
        )
        return

    forecast = await get_forecast(query, language=lang)
    if forecast is None:
        await message.answer(
            tr(lang, "city_not_found", query=query),
            reply_markup=cancel_inline(lang),
            parse_mode="HTML",
        )
        return

    await set_city(session, user, forecast.location.name, forecast.location.timezone)
    await session.refresh(user)
    notify_scheduler.schedule_user(user)
    await state.clear()
    await message.answer(
        tr(lang, "city_saved", city=forecast.location.display_name),
        reply_markup=city_menu(user.city, lang),
        parse_mode="HTML",
    )


@router.callback_query(lambda c: c.data == "notify:toggle")
async def on_notify_toggle(call: CallbackQuery, session: AsyncSession) -> None:
    user = await get_or_create_user(session, call.from_user.id, call.from_user.username)
    lang = normalize_lang(user.language)
    if not user.notify_enabled and not user.city:
        await safe_answer(call, tr(lang, "notify_need_city_alert"), show_alert=True)
        return
    if not user.notify_enabled and user.notify_time is None:
        await set_notify_time(session, user, "08:00")
    else:
        await set_notify_enabled(session, user, not user.notify_enabled)
    await session.refresh(user)
    notify_scheduler.schedule_user(user)
    current_time = user.notify_time.strftime("%H:%M") if user.notify_time else None
    await safe_edit(
        call,
        notify_text(
            user.notify_enabled,
            current_time,
            user.timezone,
            user.evening_feedback_enabled,
            lang=lang,
        ),
        reply_markup=notify_menu(
            user.notify_enabled,
            current_time,
            evening_enabled=user.evening_feedback_enabled,
            lang=lang,
        ),
        parse_mode="HTML",
    )
    await safe_answer(call)


@router.callback_query(lambda c: c.data == "notify:evening_toggle")
async def on_evening_toggle(call: CallbackQuery, session: AsyncSession) -> None:
    user = await get_or_create_user(session, call.from_user.id, call.from_user.username)
    lang = normalize_lang(user.language)
    await set_evening_feedback_enabled(session, user, not user.evening_feedback_enabled)
    await session.refresh(user)
    current_time = user.notify_time.strftime("%H:%M") if user.notify_time else None
    await safe_edit(
        call,
        notify_text(
            user.notify_enabled,
            current_time,
            user.timezone,
            user.evening_feedback_enabled,
            lang=lang,
        ),
        reply_markup=notify_menu(
            user.notify_enabled,
            current_time,
            evening_enabled=user.evening_feedback_enabled,
            lang=lang,
        ),
        parse_mode="HTML",
    )
    await safe_answer(call)


@router.callback_query(lambda c: c.data and c.data.startswith("notify:preset:"))
async def on_notify_preset(call: CallbackQuery, session: AsyncSession) -> None:
    user = await get_or_create_user(session, call.from_user.id, call.from_user.username)
    lang = normalize_lang(user.language)
    hhmm = call.data.removeprefix("notify:preset:")
    if not _TIME_RE.match(hhmm):
        await safe_answer(call)
        return
    if not user.city:
        await safe_answer(call, tr(lang, "notify_need_city_alert"), show_alert=True)
        return
    await set_notify_time(session, user, hhmm)
    await session.refresh(user)
    notify_scheduler.schedule_user(user)
    current_time = user.notify_time.strftime("%H:%M") if user.notify_time else None
    await safe_edit(
        call,
        notify_text(
            user.notify_enabled,
            current_time,
            user.timezone,
            user.evening_feedback_enabled,
            lang=lang,
        ),
        reply_markup=notify_menu(
            user.notify_enabled,
            current_time,
            evening_enabled=user.evening_feedback_enabled,
            lang=lang,
        ),
        parse_mode="HTML",
    )
    await safe_answer(call, tr(lang, "notify_set_toast", time=hhmm))


@router.callback_query(lambda c: c.data == "notify:settime")
async def on_notify_settime(call: CallbackQuery, session: AsyncSession, state: FSMContext) -> None:
    user = await get_or_create_user(session, call.from_user.id, call.from_user.username)
    await session.commit()
    lang = normalize_lang(user.language)
    await state.set_state(SettingsForm.waiting_for_time)
    await safe_edit(
        call,
        tr(lang, "notify_time_prompt"),
        reply_markup=cancel_inline(lang),
        parse_mode="HTML",
    )
    await safe_answer(call)


@router.callback_query(lambda c: c.data == "notify:set_evening_time")
async def on_notify_set_evening_time(
    call: CallbackQuery, session: AsyncSession, state: FSMContext
) -> None:
    user = await get_or_create_user(session, call.from_user.id, call.from_user.username)
    await session.commit()
    lang = normalize_lang(user.language)
    await state.set_state(SettingsForm.waiting_for_evening_time)
    prompt = (
        "Введи время вечернего опроса в формате <b>ЧЧ:ММ</b> (например, <code>21:00</code>):"
        if lang == "ru"
        else "Enter evening check-in time in <b>HH:MM</b> format (e.g. <code>21:00</code>):"
    )
    await safe_edit(call, prompt, reply_markup=cancel_inline(lang), parse_mode="HTML")
    await safe_answer(call)


@router.message(SettingsForm.waiting_for_evening_time)
async def on_evening_time_input(message: Message, session: AsyncSession, state: FSMContext) -> None:
    from_user = message.from_user
    tg_id = from_user.id if from_user else message.chat.id
    username = from_user.username if from_user else None
    user = await get_or_create_user(session, tg_id, username)
    lang = normalize_lang(user.language)

    raw = (message.text or "").strip()
    if not _TIME_RE.match(raw):
        await message.answer(
            tr(lang, "notify_time_invalid"),
            reply_markup=cancel_inline(lang),
        )
        return

    await set_evening_notify_time(session, user, raw)
    await session.refresh(user)
    notify_scheduler.schedule_user(user)
    await state.clear()

    current_time = user.notify_time.strftime("%H:%M") if user.notify_time else None
    evening_time = (
        user.evening_notify_time.strftime("%H:%M")
        if getattr(user, "evening_notify_time", None)
        else "20:30"
    )
    done_text = (
        f"Вечернее уведомление настроено на <b>{raw}</b>."
        if lang == "ru"
        else f"Evening check-in time set to <b>{raw}</b>."
    )
    await message.answer(
        done_text,
        reply_markup=notify_menu(
            user.notify_enabled,
            current_time,
            evening_time=evening_time,
            evening_enabled=user.evening_feedback_enabled,
            lang=lang,
        ),
        parse_mode="HTML",
    )


@router.message(SettingsForm.waiting_for_time)
async def on_notify_time_input(message: Message, session: AsyncSession, state: FSMContext) -> None:
    from_user = message.from_user
    tg_id = from_user.id if from_user else message.chat.id
    username = from_user.username if from_user else None
    user = await get_or_create_user(session, tg_id, username)
    lang = normalize_lang(user.language)

    raw = (message.text or "").strip()
    if not _TIME_RE.match(raw):
        await message.answer(
            tr(lang, "notify_time_invalid"),
            reply_markup=cancel_inline(lang),
        )
        return
    if not user.city:
        await state.clear()
        await message.answer(
            tr(lang, "notify_need_city_msg"),
            reply_markup=city_menu(None, lang),
        )
        return
    await set_notify_time(session, user, raw)
    await session.refresh(user)
    notify_scheduler.schedule_user(user)
    await state.clear()
    current_time = user.notify_time.strftime("%H:%M") if user.notify_time else None
    await message.answer(
        tr(lang, "notify_set_msg", time=raw),
        reply_markup=notify_menu(
            user.notify_enabled,
            current_time,
            evening_enabled=user.evening_feedback_enabled,
            lang=lang,
        ),
        parse_mode="HTML",
    )


@router.callback_query(lambda c: c.data == "bug:start")
async def on_bug_start(call: CallbackQuery, session: AsyncSession, state: FSMContext) -> None:
    user = await get_or_create_user(session, call.from_user.id, call.from_user.username)
    await session.commit()
    lang = normalize_lang(user.language)
    if _bug_target_id() is None:
        await safe_answer(call, tr(lang, "bug_no_target"), show_alert=True)
        return
    await state.set_state(BugForm.waiting_for_bug)
    await safe_edit(
        call,
        tr(lang, "ask_bug"),
        reply_markup=cancel_inline(lang),
        parse_mode="HTML",
    )
    await safe_answer(call)


@router.message(BugForm.waiting_for_bug)
async def on_bug_input(message: Message, session: AsyncSession, state: FSMContext) -> None:
    from_user = message.from_user
    tg_id = from_user.id if from_user else message.chat.id
    username = from_user.username if from_user else None
    user = await get_or_create_user(session, tg_id, username)
    lang = normalize_lang(user.language)

    report = (message.text or "").strip()
    if not report or report.startswith("/"):
        await message.answer(
            tr(lang, "ask_bug"), reply_markup=cancel_inline(lang), parse_mode="HTML"
        )
        return

    target_id = _bug_target_id()
    if target_id is None:
        await state.clear()
        await message.answer(tr(lang, "bug_no_target"), reply_markup=settings_menu(lang))
        return

    sender = f"@{from_user.username}" if from_user and from_user.username else f"id:{tg_id}"
    header = f"<b>bug report</b> from {sender} (<code>{tg_id}</code>)\n\n"
    await message.bot.send_message(target_id, f"{header}{report}", parse_mode="HTML")
    await state.clear()
    await message.answer(tr(lang, "bug_sent"), reply_markup=settings_menu(lang))


@router.callback_query(lambda c: c.data == "fsm:cancel")
async def on_fsm_cancel(call: CallbackQuery, session: AsyncSession, state: FSMContext) -> None:
    await state.clear()
    user = await get_or_create_user(session, call.from_user.id, call.from_user.username)
    await session.commit()
    lang = normalize_lang(user.language)
    await send_or_edit_photo(
        call,
        cache_key=("section", "settings", lang),
        caption=tr(lang, "settings_title"),
        reply_markup=settings_menu(lang),
        filename=f"{lang}_settings.png",
        raw_bytes_factory=_settings_image_factory(lang),
        ttl_sec=3600.0,
    )
    await safe_answer(call)

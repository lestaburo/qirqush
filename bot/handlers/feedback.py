from aiogram import Router
from aiogram.types import CallbackQuery
from sqlalchemy.ext.asyncio import AsyncSession

from core.i18n import normalize_lang, tr
from db.crud import apply_outfit_feedback, get_or_create_user

from .. import scheduler as notify_scheduler
from .common import safe_answer, safe_edit

router = Router(name="feedback")


@router.callback_query(lambda c: c.data == "fb:disable")
async def on_feedback_disable(call: CallbackQuery, session: AsyncSession) -> None:
    user = await get_or_create_user(session, call.from_user.id, call.from_user.username)
    lang = normalize_lang(user.language)
    user.evening_feedback_enabled = False
    await session.commit()
    await session.refresh(user)
    notify_scheduler.schedule_user(user)
    await safe_edit(call, tr(lang, "evening_disabled"))
    await safe_answer(call, tr(lang, "disabled_short"))


@router.callback_query(lambda c: bool(c.data and c.data.startswith("fb:")))
async def on_feedback_choice(call: CallbackQuery, session: AsyncSession) -> None:
    if not call.data:
        return
    parts = call.data.split(":")
    if len(parts) != 3:
        await safe_answer(call)
        return
    _, raw_id, choice = parts
    if choice not in {"cold", "ok", "hot"}:
        await safe_answer(call)
        return

    user = await get_or_create_user(session, call.from_user.id, call.from_user.username)
    lang = normalize_lang(user.language)
    updated = await apply_outfit_feedback(
        session,
        user=user,
        log_id=int(raw_id),
        feedback=choice,
    )
    if updated is None:
        await safe_answer(call, tr(lang, "log_missing"), show_alert=True)
        return

    key_map = {"cold": "fb_cold", "ok": "fb_ok", "hot": "fb_hot"}
    await safe_edit(call, tr(lang, key_map[choice]))
    await safe_answer(call, tr(lang, "fb_saved"))

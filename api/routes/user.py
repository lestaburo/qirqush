import os
from datetime import time

import httpx
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from api.auth import TelegramAuthUser, get_current_tg_user
from api.schemas import BugReportIn, UserProfileOut, UserSettingsIn
from core.geocoding import geocode
from core.i18n import normalize_lang
from db.base import SessionLocal
from db.crud import get_or_create_user

router = APIRouter(prefix="/api/user", tags=["user"])


async def get_db():
    async with SessionLocal() as session:
        yield session


def _bug_target_id() -> int | None:
    for key in ("BUG_REPORT_CHAT_ID", "ADMIN_TG_ID", "DEV_TG_ID"):
        raw = os.getenv(key, "").strip()
        if raw.isdigit():
            return int(raw)
    return None


def _bot_token() -> str | None:
    raw = os.getenv("BOT_TOKEN", "").strip()
    return raw or None


def _to_profile(user) -> UserProfileOut:
    notify_str = user.notify_time.strftime("%H:%M") if getattr(user, "notify_time", None) else None
    return UserProfileOut(
        tg_id=user.tg_id,
        language=normalize_lang(getattr(user, "language", None)),
        city=user.city,
        notify_enabled=bool(getattr(user, "notify_enabled", False)),
        notify_time=notify_str,
        evening_feedback_enabled=bool(getattr(user, "evening_feedback_enabled", False)),
        comfort_offset=int(getattr(user, "comfort_offset", 0) or 0),
    )


@router.get("", response_model=UserProfileOut)
async def read_profile(
    tg_user: TelegramAuthUser = Depends(get_current_tg_user),
    session: AsyncSession = Depends(get_db),
) -> UserProfileOut:
    user = await get_or_create_user(session, tg_user.id, None)
    await session.commit()
    return _to_profile(user)


@router.patch("/settings", response_model=UserProfileOut)
async def update_settings(
    payload: UserSettingsIn,
    tg_user: TelegramAuthUser = Depends(get_current_tg_user),
    session: AsyncSession = Depends(get_db),
) -> UserProfileOut:
    user = await get_or_create_user(session, tg_user.id, None)

    if payload.language is not None:
        user.language = normalize_lang(payload.language)

    if payload.city is not None:
        city_clean = payload.city.strip()
        loc = await geocode(city_clean)
        if loc is None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="City not found",
            )
        user.city = getattr(loc, "display_name", None) or city_clean

    if payload.notify_time is not None:
        hh, mm = map(int, payload.notify_time.split(":"))
        if not (0 <= hh <= 23 and 0 <= mm <= 59):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid time",
            )
        user.notify_time = time(hour=hh, minute=mm)
        user.notify_enabled = True

    if payload.notify_enabled is not None:
        user.notify_enabled = payload.notify_enabled

    if payload.evening_feedback_enabled is not None:
        user.evening_feedback_enabled = payload.evening_feedback_enabled

    await session.commit()
    await session.refresh(user)
    return _to_profile(user)


@router.post("/bug-report")
async def submit_bug_report(
    payload: BugReportIn,
    tg_user: TelegramAuthUser = Depends(get_current_tg_user),
    session: AsyncSession = Depends(get_db),
) -> dict:
    user = await get_or_create_user(session, tg_user.id, None)
    await session.commit()

    target_id = _bug_target_id()
    token = _bot_token()
    if target_id is None or token is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Bug report delivery is not configured",
        )

    lang = normalize_lang(getattr(user, "language", None))
    city_val = user.city or "-"
    text = (
        "<b>qırquş miniapp bug report</b>\n"
        f"From: <code>id:{tg_user.id}</code>\n"
        f"City: <code>{city_val}</code> · Lang: <code>{lang}</code>\n\n"
        f"{payload.message.strip()}"
    )

    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            resp = await client.post(
                f"https://api.telegram.org/bot{token}/sendMessage",
                json={
                    "chat_id": target_id,
                    "text": text,
                    "parse_mode": "HTML",
                },
            )
            resp.raise_for_status()
    except httpx.HTTPError as exc:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Failed to deliver bug report",
        ) from exc

    return {"ok": True}

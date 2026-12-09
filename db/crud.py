import json
import re
from datetime import UTC, datetime, time, timedelta

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from .models import OutfitLog, User

_COLD_WORDS = ("прохлад", "холод", "подмёрз", "подмерз", "зябк", "cold", "chilly", "cool")
_HOT_WORDS = ("жарк", "парит", "душно", "вспотел", "hot", "warm", "sweaty", "stuff")
_OK_WORDS = (
    "норм",
    "нормаль",
    "комфорт",
    "хорош",
    "в самый раз",
    "good",
    "fine",
    "ok",
    "okay",
    "nice",
)

_GARMENT_HEADS = (
    "штаны",
    "брюки",
    "джинсы",
    "шорты",
    "куртка",
    "ветровка",
    "худи",
    "свитшот",
    "свитер",
    "кофта",
    "футболка",
    "рубашка",
    "пальто",
    "пуховик",
    "кроссовки",
    "ботинки",
    "туфли",
    "шапка",
    "шарф",
    "pants",
    "trousers",
    "jeans",
    "shorts",
    "jacket",
    "hoodie",
    "sweater",
    "coat",
    "sneakers",
    "boots",
)

_GARMENT_RE = re.compile(
    r"(?:^|[\s,.;:!?()\"«»—-])"
    r"((?:(?:лёгк\w*|легк\w*|тёпл\w*|тепл\w*|зимн\w*|летн\w*|осенн\w*|весенн\w*|"
    r"чёрн\w*|черн\w*|бел\w*|зелён\w*|зелен\w*|син\w*|голуб\w*|красн\w*|сер\w*|бежев\w*|коричнев\w*|"
    r"light|warm|heavy|black|white|green|blue|red|grey|gray|beige|brown)\s+){0,3}"
    r"(?:" + "|".join(_GARMENT_HEADS) + r")\w*)",
    re.IGNORECASE,
)


def parse_wardrobe_list(raw: str | None) -> list[str]:
    if not raw:
        return []
    try:
        parsed = json.loads(raw)
        if isinstance(parsed, list):
            return [str(x).strip() for x in parsed if str(x).strip()]
    except Exception:
        pass
    return [part.strip() for part in raw.split("|") if part.strip()]


def extract_garments(text: str) -> list[str]:
    found: list[str] = []
    seen: set[str] = set()
    for match in _GARMENT_RE.finditer(text):
        item = re.sub(r"\s+", " ", match.group(1)).strip(' ,.;:!?"«»')
        key = item.lower()
        if item and key not in seen:
            seen.add(key)
            found.append(item)
    return found


def detect_feedback_sentiment(text: str) -> str | None:
    low = text.lower()
    if any(w in low for w in _COLD_WORDS):
        return "cold"
    if any(w in low for w in _HOT_WORDS):
        return "hot"
    if any(w in low for w in _OK_WORDS):
        return "ok"
    return None


async def get_or_create_user(
    session: AsyncSession,
    tg_id: int,
    username: str | None = None,
) -> User:
    """Найти юзера по tg_id или создать. Username обновляем, если изменился."""
    user = await session.scalar(select(User).where(User.tg_id == tg_id))
    if user is None:
        user = User(tg_id=tg_id, username=username)
        session.add(user)
        await session.commit()
        await session.refresh(user)
    elif username and user.username != username:
        user.username = username
        await session.commit()
    return user


async def set_city(
    session: AsyncSession,
    user: User,
    city: str,
    timezone: str | None = None,
) -> None:
    user.city = city
    if timezone:
        user.timezone = timezone
    await session.commit()


async def set_notify_time(
    session: AsyncSession,
    user: User,
    hhmm: str,
) -> None:
    hh, mm = map(int, hhmm.split(":"))
    user.notify_time = time(hour=hh, minute=mm)
    user.notify_enabled = True
    await session.commit()


async def set_evening_notify_time(
    session: AsyncSession,
    user: User,
    hhmm: str,
) -> None:
    hh, mm = map(int, hhmm.split(":"))
    if hasattr(user, "evening_notify_time"):
        user.evening_notify_time = time(hour=hh, minute=mm)
    user.evening_feedback_enabled = True
    await session.commit()


async def set_notify_enabled(
    session: AsyncSession,
    user: User,
    enabled: bool,
) -> None:
    user.notify_enabled = enabled
    await session.commit()


async def set_evening_feedback_enabled(
    session: AsyncSession,
    user: User,
    enabled: bool,
) -> None:
    if hasattr(user, "evening_feedback_enabled"):
        user.evening_feedback_enabled = enabled
        await session.commit()


async def set_user_language(
    session: AsyncSession,
    user: User,
    lang: str,
) -> None:
    if hasattr(user, "language"):
        user.language = lang
        await session.commit()


async def get_user(session: AsyncSession, tg_id: int) -> User | None:
    return await session.scalar(select(User).where(User.tg_id == tg_id))


async def create_outfit_log(
    session: AsyncSession,
    *,
    user: User,
    city: str,
    feels_like: float,
    temp_max: float,
    recommended_top: str,
) -> OutfitLog:
    entry = OutfitLog(
        user_id=user.id,
        city=city,
        feels_like=feels_like,
        temp_max=temp_max,
        recommended_top=recommended_top,
    )
    session.add(entry)
    await session.commit()
    await session.refresh(entry)
    return entry


async def get_similar_feedback(
    session: AsyncSession,
    *,
    user_id: int,
    target_feels_like: float,
    tolerance: float = 5.0,
) -> tuple[str, str] | None:
    """Найти последний отзыв пользователя при близкой ощущаемой температуре."""
    stmt = (
        select(OutfitLog)
        .where(
            OutfitLog.user_id == user_id,
            OutfitLog.feedback.is_not(None),
            OutfitLog.feels_like.between(
                target_feels_like - tolerance, target_feels_like + tolerance
            ),
        )
        .order_by(OutfitLog.created_at.desc())
        .limit(1)
    )
    log_entry = await session.scalar(stmt)
    if log_entry is None or log_entry.feedback is None:
        return None
    return (log_entry.recommended_top, log_entry.feedback)


async def get_latest_unanswered_log(
    session: AsyncSession,
    *,
    user_id: int,
    max_age_hours: int = 18,
) -> OutfitLog | None:
    since = datetime.now(UTC) - timedelta(hours=max_age_hours)
    stmt = (
        select(OutfitLog)
        .where(
            OutfitLog.user_id == user_id,
            OutfitLog.feedback.is_(None),
            OutfitLog.created_at >= since,
        )
        .order_by(OutfitLog.created_at.desc())
        .limit(1)
    )
    return await session.scalar(stmt)


async def apply_outfit_feedback(
    session: AsyncSession,
    *,
    user: User,
    log_id: int,
    feedback: str,
) -> OutfitLog | None:
    entry = await session.scalar(
        select(OutfitLog).where(OutfitLog.id == log_id, OutfitLog.user_id == user.id)
    )
    if entry is None:
        return None

    entry.feedback = feedback
    entry.feedback_at = datetime.now(UTC)

    if feedback == "hot":
        user.comfort_offset = max(-2, user.comfort_offset - 1)
    elif feedback == "cold":
        user.comfort_offset = min(2, user.comfort_offset + 1)

    await session.commit()
    await session.refresh(entry)
    return entry


async def add_wardrobe_items(
    session: AsyncSession,
    user: User,
    items: list[str],
) -> list[str]:
    if not hasattr(user, "wardrobe_items"):
        return []
    current = parse_wardrobe_list(user.wardrobe_items)
    existing_keys = {x.lower() for x in current}
    added: list[str] = []
    for item in items:
        clean = item.strip()
        if clean and clean.lower() not in existing_keys:
            current.append(clean)
            existing_keys.add(clean.lower())
            added.append(clean)
    if added:
        user.wardrobe_items = json.dumps(current, ensure_ascii=False)
        await session.commit()
    return added


async def record_text_outfit_feedback(
    session: AsyncSession,
    *,
    user: User,
    text: str,
) -> dict[str, object]:
    """Разобрать свободный текст об ощущениях и вещах, обновить лог/комфорт и гардероб."""
    sentiment = detect_feedback_sentiment(text)
    garments = extract_garments(text)
    added_garments = await add_wardrobe_items(session, user, garments)

    updated_log = None
    if sentiment is not None:
        latest_log = await get_latest_unanswered_log(session, user_id=user.id)
        if latest_log is not None:
            updated_log = await apply_outfit_feedback(
                session,
                user=user,
                log_id=latest_log.id,
                feedback=sentiment,
            )
        else:
            if sentiment == "hot":
                user.comfort_offset = max(-2, user.comfort_offset - 1)
            elif sentiment == "cold":
                user.comfort_offset = min(2, user.comfort_offset + 1)
            await session.commit()

    return {
        "sentiment": sentiment,
        "updated_log": updated_log,
        "added_garments": added_garments,
        "all_garments": garments,
    }

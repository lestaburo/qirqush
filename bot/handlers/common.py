import contextlib
import io
import time
from pathlib import Path

from aiogram import Router
from aiogram.exceptions import TelegramBadRequest
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.types import (
    BufferedInputFile,
    CallbackQuery,
    FSInputFile,
    InlineKeyboardMarkup,
    InputMediaPhoto,
    Message,
)
from PIL import Image, ImageDraw, ImageFont
from sqlalchemy.ext.asyncio import AsyncSession

from core.i18n import normalize_lang, tr
from db.crud import get_or_create_user

from ..keyboards import help_menu, main_menu

router = Router(name="common")

WELCOME_IMAGE_PATH = Path("assets/welcome.png")

_MEDIA_CACHE: dict[tuple, tuple[float, str | None, bytes]] = {}
_LAST_BOT_MSG_BY_CHAT: dict[int, int] = {}
_FONT_CACHE: dict[tuple[int, bool], ImageFont.ImageFont] = {}

_FONT_CANDIDATES_BOLD = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf",
]
_FONT_CANDIDATES_REGULAR = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
    "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf",
]


def _get_font(size: int, *, bold: bool = False) -> ImageFont.ImageFont:
    key = (size, bold)
    if key in _FONT_CACHE:
        return _FONT_CACHE[key]
    for p in _FONT_CANDIDATES_BOLD if bold else _FONT_CANDIDATES_REGULAR:
        if Path(p).exists():
            try:
                font = ImageFont.truetype(p, size=size)
                _FONT_CACHE[key] = font
                return font
            except OSError:
                continue
    fallback = ImageFont.load_default()
    _FONT_CACHE[key] = fallback
    return fallback


def resolve_section_image(section: str, lang: str) -> Path | None:
    norm = normalize_lang(lang)
    candidates = [
        Path(f"assets/{norm}_{section}.png"),
        Path(f"assets/{norm}.{section}.png"),
        Path(f"assets/{section}_{norm}.png"),
        Path(f"assets/{section}.png"),
    ]
    for candidate in candidates:
        if candidate.is_file():
            return candidate
    return None


def _render_section_card(section: str, lang: str) -> bytes:
    norm = normalize_lang(lang)
    width, height = 1080, 520
    bg_color = (15, 16, 19)
    panel_color = (24, 26, 31)
    border_color = (46, 50, 59)
    text_primary = (244, 245, 247)
    text_muted = (156, 163, 175)
    accent = (37, 107, 255)

    img = Image.new("RGB", (width, height), color=bg_color)
    draw = ImageDraw.Draw(img)
    pad = 44
    draw.rounded_rectangle(
        [pad, pad, width - pad, height - pad],
        radius=28,
        fill=panel_color,
        outline=border_color,
        width=2,
    )

    f_tag = _get_font(22, bold=True)
    f_title = _get_font(44, bold=True)
    f_line = _get_font(26, bold=False)

    x = pad + 44
    y = pad + 36
    draw.ellipse([x, y + 6, x + 14, y + 20], fill=accent)
    tag = "qırquş · settings" if section == "settings" else "qırquş · guide"
    if norm == "ru":
        tag = "qırquş · настройки" if section == "settings" else "qırquş · помощь"
    draw.text((x + 24, y), tag, font=f_tag, fill=text_muted)

    y += 50
    title = tr(norm, "settings_title" if section == "settings" else "help_title")
    draw.text((x, y), title[:40], font=f_title, fill=text_primary)

    y += 74
    if section == "settings":
        lines = (
            [
                "Город, утренние и вечерние уведомления",
                "Язык интерфейса и баг-репорт",
            ]
            if norm == "ru"
            else [
                "City, morning & evening notifications",
                "Interface language & bug report",
            ]
        )
    else:
        lines = (
            [
                "Прогноз сейчас и на 7 дней с карточками",
                "Подбор одежды под погоду и твой комфорт",
            ]
            if norm == "ru"
            else [
                "Current & 7-day forecast cards",
                "Outfit guidance tuned to your comfort",
            ]
        )

    for idx, line in enumerate(lines):
        draw.text((x, y + idx * 44), line[:64], font=f_line, fill=text_muted)

    buf = io.BytesIO()
    img.save(buf, format="PNG", optimize=False, compress_level=3)
    return buf.getvalue()


async def send_or_edit_photo(
    call: CallbackQuery,
    *,
    cache_key: tuple,
    caption: str,
    reply_markup: InlineKeyboardMarkup | None,
    filename: str,
    raw_bytes_factory,
    ttl_sec: float = 180.0,
) -> None:
    """Отправить фото с кэшем file_id или обновить текущее сообщение, если оно последнее."""
    msg = call.message
    if msg is None:
        return

    chat_id = msg.chat.id
    now_ts = time.monotonic()
    entry = _MEDIA_CACHE.get(cache_key)
    file_id: str | None = None
    png_bytes: bytes | None = None

    if entry is not None and (now_ts - entry[0]) <= ttl_sec:
        file_id, png_bytes = entry[1], entry[2]
    else:
        png_bytes = raw_bytes_factory()
        _MEDIA_CACHE[cache_key] = (now_ts, None, png_bytes)

    media_input = file_id if file_id else BufferedInputFile(png_bytes, filename=filename)
    last_bot_msg_id = _LAST_BOT_MSG_BY_CHAT.get(chat_id)
    is_last_message = last_bot_msg_id is None or msg.message_id >= last_bot_msg_id

    if is_last_message and msg.photo and len(caption) <= 1024:
        try:
            await msg.edit_media(
                media=InputMediaPhoto(media=media_input, caption=caption, parse_mode="HTML"),
                reply_markup=reply_markup,
            )
            _LAST_BOT_MSG_BY_CHAT[chat_id] = msg.message_id
            return
        except TelegramBadRequest as exc:
            if "message is not modified" in exc.message:
                _LAST_BOT_MSG_BY_CHAT[chat_id] = msg.message_id
                return

    if len(caption) <= 1024:
        sent = await msg.answer_photo(
            photo=media_input,
            caption=caption,
            reply_markup=reply_markup,
            parse_mode="HTML",
        )
        _LAST_BOT_MSG_BY_CHAT[chat_id] = sent.message_id
        if not file_id and sent.photo:
            _MEDIA_CACHE[cache_key] = (time.monotonic(), sent.photo[-1].file_id, png_bytes)
        return

    sent = await msg.answer(caption, reply_markup=reply_markup, parse_mode="HTML")
    _LAST_BOT_MSG_BY_CHAT[chat_id] = sent.message_id


def main_text(lang: str) -> str:
    norm = normalize_lang(lang)
    return f"{tr(norm, 'main_title')}\n\n{tr(norm, 'main_body')}"


def help_text(lang: str) -> str:
    norm = normalize_lang(lang)
    return f"{tr(norm, 'help_title')}\n\n{tr(norm, 'help_body')}"


def city_text(city: str | None, lang: str) -> str:
    norm = normalize_lang(lang)
    if city:
        return tr(norm, "city_current", city=city)
    return tr(norm, "city_set")


def notify_text(
    enabled: bool,
    current_time: str | None,
    tz: str | None,
    evening_enabled: bool = True,
    lang: str = "en",
) -> str:
    norm = normalize_lang(lang)
    lines = [tr(norm, "notify_title"), ""]
    lines.append(
        tr(norm, "notify_time_set", time=current_time)
        if current_time
        else tr(norm, "notify_time_unset")
    )
    if tz:
        lines.append(tr(norm, "notify_tz", tz=tz))
    lines.append(tr(norm, "notify_morning_on" if enabled else "notify_morning_off"))
    lines.append(tr(norm, "notify_evening_on" if evening_enabled else "notify_evening_off"))
    if not current_time:
        lines.append("")
        lines.append(tr(norm, "notify_hint"))
    return "\n".join(lines)


async def safe_edit(
    call: CallbackQuery,
    text: str,
    *,
    reply_markup: InlineKeyboardMarkup | None = None,
    parse_mode: str | None = None,
) -> None:
    if call.message is None:
        return
    _LAST_BOT_MSG_BY_CHAT[call.message.chat.id] = call.message.message_id
    try:
        if getattr(call.message, "photo", None) and getattr(call.message, "text", None) is None:
            await call.message.edit_caption(
                caption=text,
                reply_markup=reply_markup,
                parse_mode=parse_mode,
            )
        else:
            await call.message.edit_text(
                text,
                reply_markup=reply_markup,
                parse_mode=parse_mode,
            )
    except TelegramBadRequest as exc:
        if "message is not modified" in exc.message:
            return
        if "there is no text in the message to edit" in exc.message and call.message.chat:
            sent = await call.message.answer(text, reply_markup=reply_markup, parse_mode=parse_mode)
            _LAST_BOT_MSG_BY_CHAT[call.message.chat.id] = sent.message_id
            return
        raise


async def safe_answer(
    call: CallbackQuery,
    text: str | None = None,
    *,
    show_alert: bool = False,
) -> None:
    with contextlib.suppress(TelegramBadRequest):
        await call.answer(text=text, show_alert=show_alert)


@router.message(Command("start"))
async def cmd_start(message: Message, session: AsyncSession, state: FSMContext) -> None:
    await state.clear()
    from_user = message.from_user
    lang = "en"
    if from_user:
        user = await get_or_create_user(session, from_user.id, from_user.username)
        await session.commit()
        lang = normalize_lang(user.language)

    text = main_text(lang)
    kb = main_menu(lang)

    if WELCOME_IMAGE_PATH.is_file() and len(text) <= 1024:
        try:
            sent = await message.answer_photo(
                photo=FSInputFile(WELCOME_IMAGE_PATH),
                caption=text,
                reply_markup=kb,
                parse_mode="HTML",
            )
            _LAST_BOT_MSG_BY_CHAT[message.chat.id] = sent.message_id
            return
        except Exception:
            pass

    sent = await message.answer(text, reply_markup=kb, parse_mode="HTML")
    _LAST_BOT_MSG_BY_CHAT[message.chat.id] = sent.message_id


@router.message(Command("help"))
async def cmd_help(message: Message, session: AsyncSession, state: FSMContext) -> None:
    await state.clear()
    lang = "en"
    if message.from_user:
        user = await get_or_create_user(session, message.from_user.id, message.from_user.username)
        await session.commit()
        lang = normalize_lang(user.language)

    text = help_text(lang)
    kb = help_menu(lang)

    def _build_help() -> bytes:
        custom_path = resolve_section_image("help", lang)
        if custom_path is not None:
            return custom_path.read_bytes()
        return _render_section_card("help", lang)

    if len(text) <= 1024:
        try:
            sent = await message.answer_photo(
                photo=BufferedInputFile(_build_help(), filename=f"{lang}_help.png"),
                caption=text,
                reply_markup=kb,
                parse_mode="HTML",
            )
            _LAST_BOT_MSG_BY_CHAT[message.chat.id] = sent.message_id
            return
        except Exception:
            pass

    sent = await message.answer(text, reply_markup=kb, parse_mode="HTML")
    _LAST_BOT_MSG_BY_CHAT[message.chat.id] = sent.message_id


@router.callback_query(lambda c: c.data == "menu:main")
async def on_menu_main(call: CallbackQuery, session: AsyncSession, state: FSMContext) -> None:
    await state.clear()
    user = await get_or_create_user(session, call.from_user.id, call.from_user.username)
    await session.commit()
    lang = normalize_lang(user.language)
    text = main_text(lang)
    kb = main_menu(lang)

    if WELCOME_IMAGE_PATH.is_file():
        await send_or_edit_photo(
            call,
            cache_key=("welcome", lang),
            caption=text,
            reply_markup=kb,
            filename="qirqush-welcome.png",
            raw_bytes_factory=lambda: WELCOME_IMAGE_PATH.read_bytes(),
            ttl_sec=3600.0,
        )
    else:
        await safe_edit(call, text, reply_markup=kb, parse_mode="HTML")
    await safe_answer(call)


@router.callback_query(lambda c: c.data == "menu:help")
async def on_menu_help(call: CallbackQuery, session: AsyncSession) -> None:
    user = await get_or_create_user(session, call.from_user.id, call.from_user.username)
    await session.commit()
    lang = normalize_lang(user.language)

    def _build_help() -> bytes:
        custom_path = resolve_section_image("help", lang)
        if custom_path is not None:
            return custom_path.read_bytes()
        return _render_section_card("help", lang)

    await send_or_edit_photo(
        call,
        cache_key=("section", "help", lang),
        caption=help_text(lang),
        reply_markup=help_menu(lang),
        filename=f"{lang}_help.png",
        raw_bytes_factory=_build_help,
        ttl_sec=3600.0,
    )
    await safe_answer(call)

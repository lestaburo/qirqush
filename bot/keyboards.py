from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup

from core.i18n import normalize_lang


def main_menu(lang: str = "en") -> InlineKeyboardMarkup:
    norm = normalize_lang(lang)
    if norm == "ru":
        return InlineKeyboardMarkup(
            inline_keyboard=[
                [
                    InlineKeyboardButton(text="🌡 Сейчас", callback_data="menu:now"),
                    InlineKeyboardButton(text="🗓 7 дней", callback_data="menu:week"),
                ],
                [
                    InlineKeyboardButton(text="⚙️ Настройки", callback_data="menu:settings"),
                    InlineKeyboardButton(text="📖 Помощь", callback_data="menu:help"),
                ],
            ]
        )
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="🌡 Now", callback_data="menu:now"),
                InlineKeyboardButton(text="🗓 7 Days", callback_data="menu:week"),
            ],
            [
                InlineKeyboardButton(text="⚙️ Settings", callback_data="menu:settings"),
                InlineKeyboardButton(text="📖 Help", callback_data="menu:help"),
            ],
        ]
    )


def back_button(lang: str = "en", *, target: str = "menu:main") -> InlineKeyboardButton:
    norm = normalize_lang(lang)
    return InlineKeyboardButton(
        text="⬅️ Back" if norm == "en" else "⬅️ Назад",
        callback_data=target,
    )


def help_menu(lang: str = "en") -> InlineKeyboardMarkup:
    norm = normalize_lang(lang)
    bug_text = "🐞 Report bug" if norm == "en" else "🐞 Баг-репорт"
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text=bug_text, callback_data="bug:start")],
            [back_button(norm, target="menu:main")],
        ]
    )


def settings_menu(lang: str = "en") -> InlineKeyboardMarkup:
    norm = normalize_lang(lang)
    if norm == "ru":
        return InlineKeyboardMarkup(
            inline_keyboard=[
                [
                    InlineKeyboardButton(text="📍 Город", callback_data="menu:city"),
                    InlineKeyboardButton(text="⏰ Уведомления", callback_data="menu:notify"),
                ],
                [
                    InlineKeyboardButton(text="🌐 Язык: RU", callback_data="menu:lang"),
                ],
                [back_button(norm, target="menu:main")],
            ]
        )
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="📍 City", callback_data="menu:city"),
                InlineKeyboardButton(text="⏰ Notifications", callback_data="menu:notify"),
            ],
            [
                InlineKeyboardButton(text="🌐 Language: EN", callback_data="menu:lang"),
            ],
            [back_button(norm, target="menu:main")],
        ]
    )


def city_menu(city: str | None, lang: str = "en") -> InlineKeyboardMarkup:
    norm = normalize_lang(lang)
    if norm == "ru":
        return InlineKeyboardMarkup(
            inline_keyboard=[
                [InlineKeyboardButton(text="✏️ Изменить город", callback_data="city:change")],
                [InlineKeyboardButton(text="🌡 Прогноз тут", callback_data="city:now")],
                [back_button(norm, target="menu:settings")],
            ]
        )
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="✏️ Change city", callback_data="city:change")],
            [InlineKeyboardButton(text="🌡 Forecast here", callback_data="city:now")],
            [back_button(norm, target="menu:settings")],
        ]
    )


def notify_menu(
    enabled: bool,
    current_time: str | None,
    *,
    evening_time: str = "20:30",
    evening_enabled: bool = True,
    lang: str = "en",
) -> InlineKeyboardMarkup:
    norm = normalize_lang(lang)
    if norm == "ru":
        toggle_text = "🔕 Выключить утренние" if enabled else "🔔 Включить утренние"
        time_text = f"🕒 Время: {current_time}" if current_time else "🕒 Задать время"
        evening_text = "🌆 Вечерний опрос: вкл" if evening_enabled else "🌙 Вечерний опрос: выкл"
        evening_time_text = f"🌆 Время вечера: {evening_time}"
    else:
        toggle_text = "🔕 Disable morning" if enabled else "🔔 Enable morning"
        time_text = f"🕒 Time: {current_time}" if current_time else "🕒 Set time"
        evening_text = "🌆 Evening check-in: on" if evening_enabled else "🌙 Evening check-in: off"
        evening_time_text = f"🌆 Evening time: {evening_time}"

    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text=time_text, callback_data="notify:settime")],
            [
                InlineKeyboardButton(text="07:00", callback_data="notify:preset:07:00"),
                InlineKeyboardButton(text="08:00", callback_data="notify:preset:08:00"),
                InlineKeyboardButton(text="09:00", callback_data="notify:preset:09:00"),
            ],
            [InlineKeyboardButton(text=evening_time_text, callback_data="notify:set_evening_time")],
            [InlineKeyboardButton(text=toggle_text, callback_data="notify:toggle")],
            [InlineKeyboardButton(text=evening_text, callback_data="notify:evening_toggle")],
            [back_button(norm, target="menu:settings")],
        ]
    )


def evening_feedback_keyboard(log_id: int, lang: str = "en") -> InlineKeyboardMarkup:
    norm = normalize_lang(lang)
    if norm == "ru":
        return InlineKeyboardMarkup(
            inline_keyboard=[
                [
                    InlineKeyboardButton(text="🥶 Холодно", callback_data=f"fb:{log_id}:cold"),
                    InlineKeyboardButton(text="👌 Норм", callback_data=f"fb:{log_id}:ok"),
                    InlineKeyboardButton(text="🥵 Жарко", callback_data=f"fb:{log_id}:hot"),
                ],
                [
                    InlineKeyboardButton(
                        text="🔕 Отключить вечерние опросы",
                        callback_data="fb:disable",
                    ),
                ],
            ]
        )
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="🥶 Cold", callback_data=f"fb:{log_id}:cold"),
                InlineKeyboardButton(text="👌 Good", callback_data=f"fb:{log_id}:ok"),
                InlineKeyboardButton(text="🥵 Warm", callback_data=f"fb:{log_id}:hot"),
            ],
            [
                InlineKeyboardButton(
                    text="🔕 Turn off evening check-ins",
                    callback_data="fb:disable",
                ),
            ],
        ]
    )


def cancel_inline(lang: str = "en") -> InlineKeyboardMarkup:
    norm = normalize_lang(lang)
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="❌ Cancel" if norm == "en" else "❌ Отмена", callback_data="fsm:cancel"
                )
            ],
        ]
    )

from __future__ import annotations

SUPPORTED_LANGS = ("en", "ru")


def normalize_lang(lang: str | None) -> str:
    if not lang:
        return "en"
    code = lang.strip().lower()[:2]
    return code if code in SUPPORTED_LANGS else "en"


WEATHER_CODES_I18N: dict[str, dict[int, str]] = {
    "en": {
        0: "clear sky",
        1: "mainly clear",
        2: "partly cloudy",
        3: "overcast",
        45: "fog",
        48: "rime fog",
        51: "light drizzle",
        53: "drizzle",
        55: "dense drizzle",
        61: "light rain",
        63: "rain",
        65: "heavy rain",
        71: "light snow",
        73: "snow",
        75: "heavy snow",
        77: "snow grains",
        80: "rain showers",
        81: "heavy showers",
        82: "violent showers",
        85: "snow showers",
        86: "heavy snow showers",
        95: "thunderstorm",
        96: "thunderstorm with hail",
        99: "severe thunderstorm with hail",
    },
    "ru": {
        0: "ясно",
        1: "в основном ясно",
        2: "переменная облачность",
        3: "пасмурно",
        45: "туман",
        48: "изморозь",
        51: "слабая морось",
        53: "морось",
        55: "сильная морось",
        61: "небольшой дождь",
        63: "дождь",
        65: "сильный дождь",
        71: "небольшой снег",
        73: "снег",
        75: "сильный снег",
        77: "снежная крупа",
        80: "ливни",
        81: "сильные ливни",
        82: "очень сильные ливни",
        85: "снегопад",
        86: "сильный снегопад",
        95: "гроза",
        96: "гроза с градом",
        99: "сильная гроза с градом",
    },
}

WEEKDAYS_I18N: dict[str, list[str]] = {
    "en": ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"],
    "ru": ["Пн", "Вт", "Ср", "Чт", "Пт", "Сб", "Вс"],
}

MONTHS_I18N: dict[str, list[str]] = {
    "en": [
        "Jan",
        "Feb",
        "Mar",
        "Apr",
        "May",
        "Jun",
        "Jul",
        "Aug",
        "Sep",
        "Oct",
        "Nov",
        "Dec",
    ],
    "ru": [
        "января",
        "февраля",
        "марта",
        "апреля",
        "мая",
        "июня",
        "июля",
        "августа",
        "сентября",
        "октября",
        "ноября",
        "декабря",
    ],
}

WIND_DIRS_I18N: dict[str, list[str]] = {
    "en": ["N", "NE", "E", "SE", "S", "SW", "W", "NW"],
    "ru": ["С", "СВ", "В", "ЮВ", "Ю", "ЮЗ", "З", "СЗ"],
}

BOT_STRINGS: dict[str, dict[str, str]] = {
    "en": {
        "main_title": "<b>qırquş</b> · desk weather",
        "main_body": (
            "Clean forecast readout, layer calibration for how it feels, and morning briefings. "
            "Ask a question in plain text or open a section below."
        ),
        "help_title": "<b>Guide · qırquş</b>",
        "help_body": (
            "• Menu buttons — instant forecast, 7-day curve, settings, and guide.\n"
            "• <b>Settings</b> — city, morning schedule, evening check-in, language, and bug reports.\n"
            "• Plain text — ask about weather or layers (e.g., "
            '<i>"do I need an umbrella in Baku tonight?"</i>).\n'
            "• In the evening you can rate how the outfit felt to refine future picks."
        ),
        "settings_title": "<b>Settings</b>",
        "settings_body": "Location, briefings, evening check-in, language, and bug reports in one place.",
        "city_set": "No city set yet.",
        "city_current": "City: <b>{city}</b>",
        "city_prompt": (
            "<b>Enter a city name</b>\n\n"
            "For example: <code>Baku</code>, <code>Moscow</code>, <code>Barcelona</code>.\n"
            "Send <code>cancel</code> to exit."
        ),
        "city_invalid_name": "That does not look like a city name. Try again or send <code>cancel</code>.",
        "city_not_found": 'Could not find "{query}". Try another name or send <code>cancel</code>.',
        "city_saved": "City saved: <b>{city}</b>",
        "notify_title": "<b>Notifications</b>",
        "notify_time_set": "Time: <code>{time}</code>",
        "notify_time_unset": "Time: <i>not set</i>",
        "notify_tz": "Timezone: <code>{tz}</code>",
        "notify_morning_on": "Morning briefing: <b>enabled</b>",
        "notify_morning_off": "Morning briefing: <b>disabled</b>",
        "notify_evening_on": "Evening check-in: <b>enabled</b>",
        "notify_evening_off": "Evening check-in: <b>disabled</b>",
        "notify_hint": "Pick a preset below or enter a custom time in <code>HH:MM</code> format.",
        "notify_need_city_alert": "Set a city first",
        "notify_set_toast": "Briefing time: {time}",
        "notify_time_prompt": "<b>Enter time in HH:MM format</b>\n\nFor example: <code>07:30</code> or <code>08:00</code>.",
        "notify_time_invalid": "Use <code>HH:MM</code> format, for example <code>08:00</code>.",
        "notify_need_city_msg": "Save a city first.",
        "notify_set_msg": "Briefing scheduled for <code>{time}</code>.",
        "need_city_alert": "Set a city first",
        "forecast_err_alert": "Could not load forecast",
        "provider_down": "Weather service is temporarily unavailable. Try again in a minute.",
        "ask_city": "<b>Enter a city name</b>\n\nFor example: <code>Baku</code>, <code>London</code>, <code>Berlin</code>.",
        "bad_city_input": "That does not look like a city name. Try again.",
        "ask_time": "<b>Enter time in HH:MM format</b>\n\nFor example: <code>07:30</code> or <code>08:00</code>.",
        "bad_time_input": "Use <code>HH:MM</code> format, for example <code>08:00</code>.",
        "need_city_for_time": "Save a city first.",
        "time_saved": "Briefing scheduled for <code>{time}</code> (<code>{tz}</code>).",
        "need_time_first": "Set a time first",
        "done": "Done",
        "evening_toggled": "Evening check-in: {state}",
        "state_on": "enabled",
        "state_off": "disabled",
        "scheduled_at": "Scheduled for {time}",
        "evening_disabled": "Evening check-ins turned off. You can re-enable them in Notifications.",
        "disabled_short": "Disabled",
        "log_missing": "Log entry not found",
        "fb_cold": "Logged: felt cold — will adjust for similar weather.",
        "fb_ok": "Logged: felt comfortable.",
        "fb_hot": "Logged: felt warm — will adjust for similar weather.",
        "fb_saved": "Saved",
        "cancelled": "Cancelled",
        "city_remembered": "Saved city: <b>{city}</b>",
        "greeting": "Tell me where you are heading or what layers you need today — or open /start.",
        "offtopic": "I only help with weather forecasts and outfit layers. Enter a city or ask about weather.",
        "ai_thinking": "Thinking...",
        "ai_fallback_prefix": "Assistant is busy right now — here is a rule-based readout:\n\n",
        "ai_fallback_simple": "Assistant is temporarily busy, try again in a moment or open /start.",
        "evening_prompt": (
            "<b>Evening check-in</b>\n"
            "How did <code>{top}</code> feel today? Your rating tunes future picks."
        ),
        "lang_switched": "Language: {lang}",
        "ask_bug": "<b>Report a bug</b>\n\nDescribe what went wrong — I will forward it to the developer.",
        "bug_sent": "Sent. Thanks for the report.",
        "bug_no_target": "Bug inbox is not configured yet.",
        "bug_empty": "Please write a short description of the issue.",
        "kb_forecast": "Forecast",
        "kb_settings": "Settings",
    },
    "ru": {
        "main_title": "<b>qırquş</b> · погодный прибор",
        "main_body": (
            "Точная сводка, подбор слоёв под ощущения и утренние напоминания. "
            "Напиши вопрос в свободной форме или выбери раздел ниже."
        ),
        "help_title": "<b>Справка · qırquş</b>",
        "help_body": (
            "• Кнопки меню — быстрый прогноз, неделя, настройки и справка.\n"
            "• <b>Настройки</b> — город, расписание, вечерний отклик, язык и баг-репорты.\n"
            "• Свободный текст — вопрос ассистенту о погоде и одежде (например: "
            "<i>«нужен ли зонт вечером в Баку?»</i>).\n"
            "• Вечером можно отметить, было ли комфортно — так подбор точнее."
        ),
        "settings_title": "<b>Настройки</b>",
        "settings_body": "Город, утренние сводки, вечерний отклик, язык и баг-репорты в одном месте.",
        "city_set": "Город не задан.",
        "city_current": "Город: <b>{city}</b>",
        "city_prompt": (
            "<b>Введи название города</b>\n\n"
            "Например: <code>Баку</code>, <code>Москва</code>, <code>Барселона</code>.\n"
            "Напиши <code>отмена</code>, чтобы выйти."
        ),
        "city_invalid_name": "Не похоже на название города. Попробуй ещё раз или напиши <code>отмена</code>.",
        "city_not_found": "Не нашёл «{query}». Попробуй другое название или напиши <code>отмена</code>.",
        "city_saved": "Город сохранён: <b>{city}</b>",
        "notify_title": "<b>Уведомления</b>",
        "notify_time_set": "Время: <code>{time}</code>",
        "notify_time_unset": "Время: <i>не задано</i>",
        "notify_tz": "Таймзона: <code>{tz}</code>",
        "notify_morning_on": "Утренние сводки: <b>включены</b>",
        "notify_morning_off": "Утренние сводки: <b>выключены</b>",
        "notify_evening_on": "Вечерний отклик: <b>включён</b>",
        "notify_evening_off": "Вечерний отклик: <b>выключен</b>",
        "notify_hint": "Выбери готовое время или задай своё в формате <code>ЧЧ:ММ</code>.",
        "notify_need_city_alert": "Сначала укажи город",
        "notify_set_toast": "Время сводки: {time}",
        "notify_time_prompt": "<b>Введи время в формате ЧЧ:ММ</b>\n\nНапример: <code>07:30</code> или <code>08:00</code>.",
        "notify_time_invalid": "Формат должен быть <code>ЧЧ:ММ</code>, например <code>08:00</code>.",
        "notify_need_city_msg": "Сначала сохрани город.",
        "notify_set_msg": "Сводка назначена на <code>{time}</code>.",
        "need_city_alert": "Сначала укажи город",
        "forecast_err_alert": "Не удалось получить прогноз",
        "provider_down": "Сервис погоды временно недоступен. Попробуй через минуту.",
        "ask_city": "<b>Введи название города</b>\n\nНапример: <code>Баку</code>, <code>Москва</code>, <code>London</code>.",
        "bad_city_input": "Не похоже на название города. Попробуй ещё раз.",
        "ask_time": "<b>Введи время в формате ЧЧ:ММ</b>\n\nНапример: <code>07:30</code> или <code>08:00</code>.",
        "bad_time_input": "Формат должен быть <code>ЧЧ:ММ</code>, например <code>08:00</code>.",
        "need_city_for_time": "Сначала сохрани город.",
        "time_saved": "Сводка назначена на <code>{time}</code> (<code>{tz}</code>).",
        "need_time_first": "Сначала задай время",
        "done": "Готово",
        "evening_toggled": "Вечерний отклик: {state}",
        "state_on": "включён",
        "state_off": "выключен",
        "scheduled_at": "Буду слать в {time}",
        "evening_disabled": "Вечерние опросы отключены. Включить можно в разделе «Уведомления».",
        "disabled_short": "Отключено",
        "log_missing": "Запись не найдена",
        "fb_cold": "Отметил: было прохладно — учту при похожей погоде.",
        "fb_ok": "Отметил: было комфортно.",
        "fb_hot": "Отметил: было жарко — учту при похожей погоде.",
        "fb_saved": "Записано",
        "cancelled": "Отменено",
        "city_remembered": "Запомнил город: <b>{city}</b>",
        "greeting": "Напиши, куда собираешься или что подобрать под погоду — или открой /start.",
        "offtopic": "Я помогаю только с прогнозом погоды и подбором одежды. Укажи город или спроси про погоду.",
        "ai_thinking": "Думаю...",
        "ai_fallback_prefix": "Ассистент сейчас занят — вот сводка и подбор по правилам погоды:\n\n",
        "ai_fallback_simple": "Сервис ассистента временно перегружен, попробуй через пару секунд или открой /start.",
        "evening_prompt": (
            "<b>Вечерний замер</b>\n"
            "Как прошло в <code>{top}</code>? Отметка поможет точнее настроить слои."
        ),
        "lang_switched": "Язык: {lang}",
        "ask_bug": "<b>Сообщить о баге</b>\n\nОпиши, что пошло не так — передам сообщение разработчику.",
        "bug_sent": "Отправлено. Спасибо за репорт.",
        "bug_no_target": "Канал приёма багов пока не настроен.",
        "bug_empty": "Напиши коротко, в чём проблема.",
        "kb_forecast": "Прогноз",
        "kb_settings": "Настройки",
    },
}


def tr(lang: str | None, key: str, **kwargs: object) -> str:
    norm = normalize_lang(lang)
    template = (
        BOT_STRINGS.get(norm, BOT_STRINGS["en"]).get(key) or BOT_STRINGS["en"].get(key) or key
    )
    return template.format(**kwargs) if kwargs else template

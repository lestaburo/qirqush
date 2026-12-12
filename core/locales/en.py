from __future__ import annotations

WEATHER_CODES: dict[int, str] = {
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
}

WEEKDAYS: list[str] = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]

MONTHS: list[str] = [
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
]

WIND_DIRS: list[str] = ["N", "NE", "E", "SE", "S", "SW", "W", "NW"]

STRINGS: dict[str, str] = {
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
}

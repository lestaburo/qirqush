"""Автоматические инсайты по прогнозу: аномалии, переходы, сравнения."""

from .models import Forecast


def _rain_coming(f: Forecast) -> str | None:
    """Сухо днём, дождь к вечеру."""
    today_hours = [h for h in f.hourly if h.time.date() == f.today.date]
    if not today_hours:
        return None

    before = [h for h in today_hours if 6 <= h.time.hour < 15]
    after = [h for h in today_hours if 15 <= h.time.hour <= 23]
    if not before or not after:
        return None

    dry_before = all(h.precipitation_probability < 30 for h in before)
    wet_after = [h for h in after if h.precipitation_probability >= 60]

    if dry_before and wet_after:
        first = wet_after[0]
        return f"☔ К {first.time.strftime('%H:%M')} ожидается дождь — возьми зонт"
    return None


def _temp_swing(f: Forecast) -> str | None:
    """Большой перепад в течение дня."""
    swing = f.today.temp_max - f.today.temp_min
    if swing >= 10:
        return (
            f"🌡 Резкий перепад температуры: от {f.today.temp_min:+.0f}° до {f.today.temp_max:+.0f}°"
        )
    return None


def _wind_picks_up(f: Forecast) -> str | None:
    """К вечеру усиливается ветер."""
    today_hours = [h for h in f.hourly if h.time.date() == f.today.date]
    morning = [h for h in today_hours if 6 <= h.time.hour < 12]
    evening = [h for h in today_hours if 18 <= h.time.hour <= 22]
    if not morning or not evening:
        return None

    m_avg = sum(h.wind_speed for h in morning) / len(morning)
    e_avg = sum(h.wind_speed for h in evening) / len(evening)
    if e_avg - m_avg >= 15:
        return f"💨 К вечеру усилится ветер — до {e_avg:.0f} км/ч"
    return None


def _vs_yesterday(f: Forecast) -> str | None:
    """Сегодня теплее/холоднее вчера."""
    if f.yesterday is None:
        return None

    diff = f.today.temp_max - f.yesterday.temp_max
    if diff >= 5:
        return f"📈 Теплее вчерашнего на {diff:.0f}°"
    if diff <= -5:
        return f"📉 Холоднее вчерашнего на {abs(diff):.0f}°"
    return None


def _tomorrow_change(f: Forecast) -> str | None:
    """Завтра заметно холоднее/теплее."""
    if f.tomorrow is None:
        return None

    diff = f.tomorrow.temp_max - f.today.temp_max
    if diff >= 6:
        return f"🌤 Завтра теплее: {f.tomorrow.temp_max:+.0f}° вместо {f.today.temp_max:+.0f}°"
    if diff <= -6:
        return (
            f"🥶 Завтра заметно холоднее: "
            f"{f.tomorrow.temp_max:+.0f}° вместо {f.today.temp_max:+.0f}°"
        )
    return None


def _uv_warning(f: Forecast) -> str | None:
    if f.today.uv_index_max >= 7:
        return f"🧴 Высокий UV-индекс ({f.today.uv_index_max:.0f}) — не забудь SPF"
    return None


def _extreme_temp(f: Forecast) -> str | None:
    if f.today.temp_max >= 32:
        return f"🥵 Жара до {f.today.temp_max:+.0f}° — пей больше воды"
    if f.today.temp_min <= -15:
        return f"🥶 Мороз до {f.today.temp_min:+.0f}° — одевайся максимально тепло"
    return None


def get_insights(f: Forecast) -> list[str]:
    """Собрать все сработавшие инсайты в список."""
    checks = [
        _rain_coming,
        _tomorrow_change,
        _temp_swing,
        _wind_picks_up,
        _vs_yesterday,
        _extreme_temp,
        _uv_warning,
    ]
    return [msg for check in checks if (msg := check(f))]


# ── Хелпер для направления ветра ─────────────────────────────

_DIRS = ["С", "СВ", "В", "ЮВ", "Ю", "ЮЗ", "З", "СЗ"]


def wind_direction_label(deg: int) -> str:
    return _DIRS[round(deg / 45) % 8]

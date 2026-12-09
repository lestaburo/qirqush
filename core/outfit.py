from dataclasses import dataclass, field

from core.i18n import normalize_lang

from .models import Forecast

WET_CODES = {51, 53, 55, 61, 63, 65, 71, 73, 75, 77, 80, 81, 82, 85, 86, 95, 96, 99}
RAIN_ONLY_CODES = {51, 53, 55, 61, 63, 65, 80, 81, 82, 95, 96, 99}

_TOP_LEVELS: dict[str, list[tuple[float, str, str]]] = {
    "en": [
        (
            -10.0,
            "down parka or heavy winter jacket with a warm base",
            "Deep freeze — a heavy insulated parka or winter coat is essential.",
        ),
        (0.0, "winter coat", "A winter coat is a must."),
        (10.0, "mid-season jacket", "A jacket makes sense here."),
        (18.0, "light jacket or chunky knit", "Light jacket or heavy knit."),
        (25.0, "tee and a light evening layer", "T-shirt weather, easy going out."),
        (999.0, "light tee", "Warm out — keep layers minimal."),
    ],
    "ru": [
        (
            -10.0,
            "пуховик или зимняя куртка с тёплым слоем",
            "Очень холодно — нужен тёплый пуховик или зимняя куртка с утеплением.",
        ),
        (0.0, "зимняя куртка", "Зимняя куртка обязательна."),
        (10.0, "демисезонная куртка", "Куртка не помешает."),
        (18.0, "лёгкая куртка или плотный свитер", "Лёгкая куртка или свитер."),
        (25.0, "футболка и лёгкая кофта на вечер", "Футболка, комфортно."),
        (999.0, "лёгкая футболка", "Жарко — одевайся максимально легко."),
    ],
}


@dataclass(frozen=True)
class OutfitAdvice:
    top_item: str
    top_line: str
    footwear_line: str
    extras: list[str] = field(default_factory=list)


def _base_top_index(effective_temp: float, levels: list[tuple[float, str, str]]) -> int:
    for idx, (threshold, _, _) in enumerate(levels):
        if effective_temp <= threshold:
            return idx
    return len(levels) - 1


def _had_rain_yesterday_evening(f: Forecast) -> bool:
    yesterday_date = f.today.date.fromordinal(f.today.date.toordinal() - 1)
    evening_hours = [h for h in f.hourly if h.time.date() == yesterday_date and h.time.hour >= 18]
    if any(
        (h.precipitation >= 0.3) or (h.weather_code in WET_CODES and h.precipitation > 0)
        for h in evening_hours
    ):
        return True
    return bool(f.yesterday is not None and f.yesterday.precipitation_sum >= 2.0)


def build_outfit_advice(
    f: Forecast,
    *,
    comfort_offset: int = 0,
    last_feedback: tuple[str, str] | None = None,
    lang: str = "en",
) -> OutfitAdvice:
    norm = normalize_lang(lang)
    levels = _TOP_LEVELS[norm]
    if f.today.temp_max <= 12:
        base_temp = min(f.current.feels_like, f.today.temp_max)
    else:
        base_temp = f.today.temp_max
    effective_temp = base_temp - (comfort_offset * 2.5)

    idx = _base_top_index(effective_temp, levels)
    top_item, top_line = levels[idx][1], levels[idx][2]

    if last_feedback is not None:
        prev_item, fb = last_feedback
        if fb == "hot" and idx + 1 < len(levels):
            lighter_item = levels[idx + 1][1]
            if norm == "ru":
                top_line = (
                    f"Обычно при такой погоде подошёл бы вариант «{top_item}», "
                    f"но в прошлый раз при похожей погоде тебе было жарко — "
                    f"лучше выбрать «{lighter_item}»."
                )
            else:
                top_line = (
                    f"{top_item.capitalize()} fits this baseline, "
                    f"but you felt warm in similar weather last time — "
                    f"go with {lighter_item} instead."
                )
            top_item = lighter_item
        elif fb == "cold" and idx - 1 >= 0:
            warmer_item = levels[idx - 1][1]
            if norm == "ru":
                top_line = (
                    f"Обычно хватило бы варианта «{top_item}», "
                    f"но в прошлый раз при похожей погоде тебе было прохладно — "
                    f"лучше надеть «{warmer_item}»."
                )
            else:
                top_line = (
                    f"{top_item.capitalize()} usually works here, "
                    f"but you felt chilly in similar weather last time — "
                    f"wear {warmer_item} instead."
                )
            top_item = warmer_item
        elif fb == "ok" and prev_item == top_item:
            suffix = (
                " Прошлый раз при похожей погоде было комфортно."
                if norm == "ru"
                else " Matched your comfort last time."
            )
            top_line = f"{top_line}{suffix}"

    rain_today = (
        f.today.precipitation_probability_max >= 50
        or f.today.precipitation_sum >= 0.5
        or f.current.weather_code in RAIN_ONLY_CODES
    )
    snow_today = f.current.weather_code in {71, 73, 75, 77, 85, 86} or (
        f.today.temp_max <= 1 and f.today.precipitation_sum >= 0.5
    )
    yesterday_wet_evening = _had_rain_yesterday_evening(f)

    if norm == "ru":
        if snow_today:
            footwear_line = "🥾 Обувь: тёплая закрытая обувь с нескользящей подошвой."
        elif rain_today:
            footwear_line = (
                "🥾 Обувь: лучше надеть водонепроницаемую обувь — сегодня ожидается дождь."
            )
        elif yesterday_wet_evening:
            footwear_line = (
                "🥾 Обувь: вчера вечером прошёл дождь — на улице может быть сыро и мокро, "
                "лучше выбрать водонепроницаемую обувь."
            )
        elif f.today.temp_max <= 2:
            footwear_line = "🥾 Обувь: утеплённая закрытая обувь по сезону."
        elif f.today.temp_max >= 22:
            footwear_line = "👟 Обувь: лёгкая дышащая обувь."
        else:
            footwear_line = "👟 Обувь: удобная закрытая обувь на каждый день."

        extras: list[str] = []
        if rain_today or f.today.precipitation_probability_max >= 60:
            extras.append("🌂 Не забудь зонт")
        if f.today.wind_gusts_max >= 45 or f.current.wind_speed >= 30:
            extras.append("💨 Ветрозащитный слой или капюшон")
        if f.today.temp_min <= -5:
            extras.append("🧤 Шапка и перчатки")
        if f.today.uv_index_max >= 7:
            extras.append("🕶 Очки и SPF")
    else:
        if snow_today:
            footwear_line = "🥾 Footwear: insulated closed shoes with grip."
        elif rain_today:
            footwear_line = "🥾 Footwear: waterproof shoes recommended — rain is in the forecast."
        elif yesterday_wet_evening:
            footwear_line = (
                "🥾 Footwear: rain yesterday evening may leave wet patches — "
                "waterproof shoes are safer."
            )
        elif f.today.temp_max <= 2:
            footwear_line = "🥾 Footwear: warm seasonal closed shoes."
        elif f.today.temp_max >= 22:
            footwear_line = "👟 Footwear: light, breathable shoes."
        else:
            footwear_line = "👟 Footwear: comfortable everyday closed shoes."

        extras = []
        if rain_today or f.today.precipitation_probability_max >= 60:
            extras.append("🌂 Bring an umbrella")
        if f.today.wind_gusts_max >= 45 or f.current.wind_speed >= 30:
            extras.append("💨 Wind shell or hood")
        if f.today.temp_min <= -5:
            extras.append("🧤 Hat and gloves")
        if f.today.uv_index_max >= 7:
            extras.append("🕶 Sunglasses & SPF")

    return OutfitAdvice(
        top_item=top_item,
        top_line=top_line,
        footwear_line=footwear_line,
        extras=extras,
    )

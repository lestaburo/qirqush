"""Агент: промпт → LLM → tool calls → ответ."""

import asyncio
import logging
import random
from typing import Any

from google import genai
from google.genai import types
from google.genai.errors import ClientError, ServerError

from core.i18n import normalize_lang

from . import tools
from .config import GEMINI_API_KEY, MAX_TOOL_ITERATIONS, MODEL_NAME

log = logging.getLogger(__name__)

_client = genai.Client(api_key=GEMINI_API_KEY)

TOOL_REGISTRY: dict[str, Any] = {
    "get_weather": tools.get_weather,
    "get_outfit_history": tools.get_outfit_history,
}

TOOL_DECLARATIONS = [
    {
        "name": "get_weather",
        "description": (
            "Получить прогноз погоды для города: текущую погоду, почасовой прогноз (например на 19:00), "
            "данные за вчерашний день (yesterday) для сравнения и прогноз на несколько дней."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "city": {
                    "type": "string",
                    "description": "Название города (Москва, Баку, London)",
                },
                "days": {
                    "type": "integer",
                    "description": "Сколько дней прогноза (1-7). По умолчанию 1.",
                },
            },
            "required": ["city"],
        },
    },
    {
        "name": "get_outfit_history",
        "description": "Получить историю оценок одежды и запомненный гардероб/предпочтения пользователя",
        "parameters": {
            "type": "object",
            "properties": {
                "tg_id": {
                    "type": "integer",
                    "description": "Telegram ID пользователя из контекста",
                },
                "limit": {
                    "type": "integer",
                    "description": "Сколько последних оценок вернуть (1-10). По умолчанию 5.",
                },
            },
            "required": ["tg_id"],
        },
    },
]

SYSTEM_PROMPT = """Ты — дружелюбный погодный ассистент.

У тебя есть инструменты:
- get_weather — для получения актуальной погоды, почасового прогноза (на любое время дня, например 19:00) и данных за вчерашний день (yesterday) для сравнения;
- get_outfit_history — для проверки сохранённого гардероба, предпочтений и прошлых оценок одежды пользователя.

Правила:
- Работаешь ТОЛЬКО как ассистент по погоде, одежде и комфорту.
- Отвечай на языке из контекста (по умолчанию английский en, если указан ru — на русском).
- Если пользователь спрашивает о погоде на конкретное время (например на 19:00) или сравнивает сегодня со вчерашним днём — всегда вызывай get_weather и используй данные из hourly и yesterday, а не говори, что доступен только текущий момент или нет архива.
- Если пользователь спрашивает о своих предпочтениях по погоде/одежде, запомненных вещах или прошлых оценках — всегда вызывай get_outfit_history с tg_id из контекста.
- Никогда не упоминай пользователю внутренние числа уровня комфорта (-2, -1, 0, 1, 2) или слово comfort_offset: просто учитывай предпочтения естественно.
- Оффтоп (код, «hello world», общие темы) отклоняй в 1 фразе.
- Не пиши блоки кода.
- Отвечай кратко и по делу, 1-3 предложения, дописывай мысль до конца.
- Если город неоднозначен — уточни локацию.
- Не выдумывай детали, которых нет в данных.
"""


async def _generate_with_retry(
    contents: list[types.Content],
    config: types.GenerateContentConfig,
    *,
    attempts: int = 3,
):
    """Вызов generate_content с повторными попытками при временных ошибках API."""
    last_exc: Exception | None = None
    for attempt in range(attempts):
        try:
            return await _client.aio.models.generate_content(
                model=MODEL_NAME,
                contents=contents,
                config=config,
            )
        except ServerError as e:
            last_exc = e
            wait = (1.5**attempt) + random.uniform(0, 0.5)
            log.warning(
                "Gemini %s, retry in %.1fs (attempt %d/%d)",
                getattr(e, "status_code", "?"),
                wait,
                attempt + 1,
                attempts,
            )
            await asyncio.sleep(wait)
        except ClientError as e:
            if getattr(e, "status_code", None) == 429:
                last_exc = e
                wait = (2.0**attempt) + random.uniform(0, 1.0)
                log.warning("Gemini 429, retry in %.1fs", wait)
                await asyncio.sleep(wait)
            else:
                raise
    assert last_exc is not None
    raise last_exc


def _extract_content_and_parts(response: Any) -> tuple[types.Content | None, list[Any]]:
    candidates = getattr(response, "candidates", None) or []
    if not candidates:
        return None, []
    content = getattr(candidates[0], "content", None)
    if content is None:
        return None, []
    parts = getattr(content, "parts", None) or []
    return content, list(parts)


async def _call_tool(name: str, args: dict) -> dict:
    """Вызвать реальную функцию по имени."""
    func = TOOL_REGISTRY.get(name)
    if func is None:
        return {"error": f"Unknown tool: {name}"}
    try:
        return await func(**args)
    except Exception as e:
        log.exception("Tool %s failed", name)
        return {"error": str(e)}


async def _ask_loop(
    user_message: str,
    *,
    tg_id: int | None = None,
    city: str | None = None,
    lang: str = "en",
) -> str:
    """Внутренний цикл tool-calling агента."""
    norm_lang = normalize_lang(lang)
    context_parts: list[str] = [f"lang: {norm_lang}"]
    if city:
        context_parts.append(f"default_city: {city}")
    if tg_id is not None:
        context_parts.append(f"tg_id: {tg_id}")
    context_suffix = f" [context: {', '.join(context_parts)}]" if context_parts else ""

    contents: list[types.Content] = [
        types.Content(
            role="user",
            parts=[types.Part(text=f"{user_message}{context_suffix}")],
        ),
    ]

    config = types.GenerateContentConfig(
        system_instruction=SYSTEM_PROMPT,
        tools=[{"function_declarations": TOOL_DECLARATIONS}],
        temperature=0.6,
        max_output_tokens=900,
    )

    for iteration in range(MAX_TOOL_ITERATIONS):
        log.debug("LLM call, iteration %d", iteration)
        response = await _generate_with_retry(contents, config)
        content, parts = _extract_content_and_parts(response)

        if content is None or not parts:
            finish_reason = None
            if getattr(response, "candidates", None):
                finish_reason = getattr(response.candidates[0], "finish_reason", None)
            log.warning(
                "Empty Gemini response parts (iteration=%d, finish_reason=%s)",
                iteration,
                finish_reason,
            )
            raise RuntimeError("Empty parts returned by Gemini")

        contents.append(content)

        tool_calls = [part.function_call for part in parts if getattr(part, "function_call", None)]

        if not tool_calls:
            text_parts = [part.text for part in parts if getattr(part, "text", None)]
            joined = "\n".join(text_parts).strip()
            if joined:
                return joined
            raise RuntimeError("No text parts in Gemini response")

        tool_parts = []
        for call in tool_calls:
            call_args = dict(call.args or {})
            if call.name == "get_outfit_history" and "tg_id" not in call_args and tg_id is not None:
                call_args["tg_id"] = tg_id
            if call.name == "get_weather" and "lang" not in call_args:
                call_args["lang"] = norm_lang
            result = await _call_tool(call.name, call_args)
            tool_parts.append(
                types.Part(
                    function_response=types.FunctionResponse(
                        name=call.name,
                        response=result,
                    )
                )
            )
        contents.append(types.Content(role="user", parts=tool_parts))

    raise RuntimeError("Exceeded MAX_TOOL_ITERATIONS")


async def ask(
    user_message: str,
    *,
    tg_id: int | None = None,
    city: str | None = None,
    lang: str = "en",
    timeout: float = 60.0,
) -> str:
    """Запрос к агенту с достаточным таймаутом на tool calling и ответ ИИ."""
    return await asyncio.wait_for(
        _ask_loop(user_message, tg_id=tg_id, city=city, lang=lang),
        timeout=timeout,
    )

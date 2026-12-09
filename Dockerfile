FROM python:3.14-slim

# uv для управления зависимостями
COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /usr/local/bin/

WORKDIR /app

# Сначала копируем только метаданные — слой с зависимостями кэшируется
COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-install-project --no-dev

# Потом код
COPY . .

# Устанавливаем проект (если он в editable-режиме — не нужно)
# RUN uv sync --frozen --no-dev

ENV PATH="/app/.venv/bin:$PATH" \
    PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1

CMD ["sh", "-c", "alembic upgrade head && python -m bot.main"]

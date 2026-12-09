# Qirqush

[English](README.md) | [Русский](README.ru.md)

Qirqush — погодный ассистент, объединяющий Telegram-бота, Telegram Mini App и бэкенд на FastAPI. Сервис показывает текущую погоду, прогноз на 7 дней, автоматические погодные инсайты, уведомления по расписанию в таймзоне города пользователя и AI-чат на базе данных [Open-Meteo](https://open-meteo.com/).

## Скриншоты

![Старт в Telegram](docs/screenshots/qirqush-telegram-start-mobile.png)
![Приветственный экран в Telegram](docs/screenshots/qirqush-telegram-welcome-mobile.png)
![Уведомление в Telegram](docs/screenshots/qirqush-telegram-notification-mobile.png)
![AI-чат в Telegram](docs/screenshots/qirqush-telegram-ai-mobile.png)
![Mini App — сегодня](docs/screenshots/qirqush-miniapp-today-mobile.png)
![Mini App — неделя](docs/screenshots/qirqush-miniapp-week-mobile.png)

## Возможности

Сервис отдаёт погоду сейчас и прогноз на неделю вперёд, отправляет сводки в выбранное время с учётом таймзоны города и формирует автоматические инсайты вроде грядущего дождя, резких перепадов температуры, усиления ветра или высокого UV. Пользователь может запросить погоду по любому городу, сохранить город по умолчанию, управлять ботом через инлайн-меню, открывать Mini App с экранами на сегодня и на неделю и общаться с AI-ассистентом.

## Стек

Проект написан на Python 3.14 с использованием FastAPI для REST API и Aiogram 3 для Telegram-бота, дополненного интерфейсом Telegram Mini App. За хранение данных и расписание отвечают PostgreSQL, SQLAlchemy (async), миграции Alembic и APScheduler, за окружение и зависимости — `uv`, за контейнеризацию — Docker Compose, а за проверку кода и тестов — Ruff и `pytest`.

## Архитектура

Бизнес-логика вынесена отдельно от интерфейсов и базы данных. В `core/` находятся работа с погодой и геокодингом, форматирование, инсайты, рекомендации по одежде и локализация без привязки к Telegram или БД. Запросы и авторизация живут в `api/`, логика бота, состояния FSM, клавиатуры и планировщик — в `bot/`, модели и CRUD — в `db/`, миграции — в `migrations/`, ассистент и инструменты — в `ai/`, а клиентская часть Mini App — в `miniapp/`.

## Быстрый старт

### Через Docker Compose

Склонируй репозиторий, создай `.env` из `.env.example`, укажи `BOT_TOKEN` и остальные нужные параметры и подними сервисы:

```bash
git clone git@github.com:lestaburo/qirqush.git
cd qirqush
cp .env.example .env
docker compose up -d --build
docker compose logs -f bot
```

### Локальный запуск

При установленных Python 3.14, `uv` и PostgreSQL установи зависимости, настрой `.env`, примени миграции Alembic и запусти приложение:

```bash
uv sync
cp .env.example .env
uv run alembic upgrade head
uv run python -m bot.main
```

## Переменные окружения

В `.env` задаются `BOT_TOKEN` из `@BotFather`, строка подключения `DATABASE_URL` в формате `postgresql+asyncpg://user:pass@host:port/db` и дополнительные ключи или настройки из `.env.example`.

## Разработка и проверки

Для проверки стиля кода, форматирования, тестов и миграций используются стандартные команды проекта:

```bash
uv run ruff check .
uv run ruff format .
uv run pytest
uv run alembic revision --autogenerate -m "message"
uv run alembic upgrade head
```

## Roadmap

Telegram Mini App, API на FastAPI, AI-чат, миграции и базовые тесты на `pytest` с проверкой через Ruff уже реализованы. В ближайших планах — поддержка нескольких городов для одного пользователя, еженедельный воскресный дайджест, декомпозиция крупных модулей на небольшие функции и настройка CI-проверок на GitHub.

## Лицензия

MIT

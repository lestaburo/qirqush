# Qirqush

[English](README.md) | [Русский](README.ru.md)

Qirqush is a weather assistant combining a Telegram bot, a Telegram Mini App, and a FastAPI backend. It delivers current conditions, 7-day forecasts, automatic weather insights, scheduled notifications in the user's local timezone, and an AI chat powered by [Open-Meteo](https://open-meteo.com/) data.

## Screenshots

![Telegram start screen](docs/screenshots/qirqush-telegram-start-mobile.png)
![Telegram welcome screen](docs/screenshots/qirqush-telegram-welcome-mobile.png)
![Telegram scheduled notification](docs/screenshots/qirqush-telegram-notification-mobile.png)
![Telegram AI chat](docs/screenshots/qirqush-telegram-ai-mobile.png)
![Mini App today view](docs/screenshots/qirqush-miniapp-today-mobile.png)
![Mini App week view](docs/screenshots/qirqush-miniapp-week-mobile.png)

## Key Features

The service provides current weather and 7-day forecasts, morning and scheduled notifications tailored to the user's city timezone, and automatic insights such as upcoming rain, sharp temperature drops, wind gusts, or UV alerts. Users can check any city on demand, keep a default city, use inline controls in Telegram, open the Mini App for today and weekly views, or ask questions in the AI chat.

## Tech Stack

The project is built on Python 3.14 with FastAPI for the backend API and Aiogram 3 for the Telegram bot, paired with a Telegram Mini App frontend. Persistence and background jobs rely on PostgreSQL with SQLAlchemy async and Alembic migrations, APScheduler for scheduled deliveries, and `uv` for dependency management, while code quality and tests are handled with Ruff and `pytest` and packaged with Docker Compose.

## Architecture

The codebase separates domain logic from delivery and storage layers. `core/` holds weather fetching, geocoding, formatting, insights, outfit logic, and localization without depending on Telegram or the database. `api/` exposes FastAPI endpoints and Telegram authentication, `bot/` implements handlers, FSM states, keyboards, and the scheduler, `db/` manages async models and CRUD operations, `migrations/` stores Alembic migrations, `ai/` provides the assistant agent and tools, and `miniapp/` contains the web interface.

## Quick Start

### Docker Compose

Clone the repository, create your `.env` file from `.env.example`, fill in `BOT_TOKEN` and required settings, and start the stack with Docker Compose:

```bash
git clone git@github.com:lestaburo/qirqush.git
cd qirqush
cp .env.example .env
docker compose up -d --build
docker compose logs -f bot
```

### Local Development

With Python 3.14, `uv`, and PostgreSQL installed, sync dependencies, prepare the database, apply Alembic migrations, and run the bot or API:

```bash
uv sync
cp .env.example .env
uv run alembic upgrade head
uv run python -m bot.main
```

## Environment Variables

Configure `BOT_TOKEN` from `@BotFather`, `DATABASE_URL` in `postgresql+asyncpg://user:pass@host:port/db` format, and any additional API or Mini App variables defined in `.env.example`.

## Development Checks

Run Ruff for linting and formatting, `pytest` for unit tests, and Alembic for database schema changes:

```bash
uv run ruff check .
uv run ruff format .
uv run pytest
uv run alembic revision --autogenerate -m "message"
uv run alembic upgrade head
```

## Roadmap

Telegram Mini App views, FastAPI backend endpoints, AI chat, and unit tests with Ruff and `pytest` are already in place. Next steps include expanding multi-city support per user, adding a weekly Sunday digest, refining code decomposition across larger modules, and setting up automated CI checks on GitHub.

## License

MIT

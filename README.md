# 🌤 Weather Service

Телеграм-бот с утренними уведомлениями о погоде, прогнозом на неделю и
автоматическими инсайтами («к вечеру дождь — возьми зонт», «завтра холоднее на 8°»).

Данные — [Open-Meteo](https://open-meteo.com/) (без API-ключа).

## Возможности

- 🌤 Погода сейчас и на 7 дней вперёд
- ⏰ Утренняя сводка в удобное время (в таймзоне города пользователя)
- 💡 Автоматические инсайты: смена погоды, резкие перепады, усиление ветра, UV
- 🏙 Разовые запросы по любому городу + сохранённый город по умолчанию
- 🎛 Инлайн-меню прямо в чате



![Главное меню](docs/screenshots/menu.png)
![Утренняя сводка](docs/screenshots/forecast.png)

## Стек

- **Python 3.13+** — язык
- **aiogram 3** — Telegram Bot API
- **SQLAlchemy 2 (async)** + **asyncpg** — работа с БД
- **PostgreSQL 16** — хранилище
- **Alembic** — миграции
- **APScheduler** — per-user cron-задачи для уведомлений
- **httpx** — запросы к Open-Meteo
- **uv** — управление зависимостями
- **Docker + Docker Compose** — запуск одной командой

## Архитектура

```
core/    — бизнес-логика: погода, формат, инсайты (не зависит от ботов и БД)
db/      — модели и CRUD
bot/     — Telegram-бот: хендлеры, клавиатуры, FSM, планировщик
```

Ядро (`core/`) не знает ни про Telegram, ни про БД. Его можно
переиспользовать в CLI, веб-API или десктоп-виджете — поменяется только
слой доставки.

## Быстрый старт

### Через Docker (рекомендуется)

```bash
git clone git@gitlab.com:lestaburo/weather-service.git
cd weather-service

cp .env.example .env
# открой .env и вставь BOT_TOKEN из @BotFather

docker compose up -d --build
docker compose logs -f bot
```

### Локально

Нужен Python 3.13+, [uv](https://docs.astral.sh/uv/) и PostgreSQL.

```bash
uv sync

# создай БД и пользователя
sudo -u postgres psql -c "CREATE USER weather WITH PASSWORD 'weather';"
sudo -u postgres psql -c "CREATE DATABASE weather_db OWNER weather;"

cp .env.example .env
# отредактируй .env — BOT_TOKEN и DATABASE_URL

uv run alembic upgrade head
uv run python -m bot.main
```

## Переменные окружения

| Переменная | Описание |
|---|---|
| `BOT_TOKEN` | Токен бота из [@BotFather](https://t.me/BotFather) |
| `DATABASE_URL` | Строка подключения, формат `postgresql+asyncpg://user:pass@host:port/db` |

## Разработка

```bash
uv run ruff check .                                   # линтер
uv run ruff format .                                  # форматтер
uv run pytest                                         # тесты
uv run alembic revision --autogenerate -m "message"   # новая миграция
uv run alembic upgrade head                           # применить миграции
```

## Roadmap

- [ ] Telegram Mini App с графиками температуры
- [ ] Несколько городов на пользователя
- [ ] Еженедельный дайджест по воскресеньям
- [ ] Тесты + CI на GitLab

## Лицензия

MIT

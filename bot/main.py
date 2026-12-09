import asyncio
import logging
from collections.abc import Awaitable, Callable
from typing import Any

from aiogram import BaseMiddleware, Bot, Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.types import MenuButtonWebApp, TelegramObject, WebAppInfo

from db.base import SessionLocal, ensure_schema

from . import scheduler as notify_scheduler
from .config import settings
from .handlers import router

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
log = logging.getLogger("bot")


class DbSessionMiddleware(BaseMiddleware):
    async def __call__(
        self,
        handler: Callable[[TelegramObject, dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: dict[str, Any],
    ) -> Any:
        async with SessionLocal() as session:
            data["session"] = session
            return await handler(event, data)


async def main() -> None:
    await ensure_schema()
    bot = Bot(token=settings.bot_token)
    dp = Dispatcher(storage=MemoryStorage())
    dp.include_router(router)
    router.message.middleware(DbSessionMiddleware())
    router.callback_query.middleware(DbSessionMiddleware())

    await notify_scheduler.startup(bot)

    if settings.webapp_url and settings.webapp_url.startswith("https://"):
        await bot.set_chat_menu_button(
            menu_button=MenuButtonWebApp(
                text="Mini App",
                web_app=WebAppInfo(url=settings.webapp_url),
            )
        )

    log.info("Bot started")
    try:
        await dp.start_polling(bot, handle_as_task=True)
    finally:
        notify_scheduler.shutdown()


if __name__ == "__main__":
    asyncio.run(main())

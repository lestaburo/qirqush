from aiogram import Router

from . import ai_chat, common, feedback, settings, weather

router = Router(name="bot_root")
router.include_router(common.router)
router.include_router(weather.router)
router.include_router(settings.router)
router.include_router(feedback.router)
router.include_router(ai_chat.router)

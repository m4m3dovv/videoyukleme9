import asyncio
import logging
import sys
import os

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from aiogram import Bot, Dispatcher
from aiogram.enums import ParseMode
from aiogram.client.default import DefaultBotProperties
from aiogram.fsm.storage.redis import RedisStorage

from config import settings
from database import create_tables
from bot.handlers import main_router
from bot.middlewares import RateLimitMiddleware, AntiSpamMiddleware, UserActivityMiddleware
from bot.middlewares.db import DbSessionMiddleware
from bot.utils.logger import setup_logging

logger = logging.getLogger(__name__)


async def main():
    setup_logging()
    logger.info("🤖 Video Downloader Bot başladılır...")

    # Create DB tables
    await create_tables()

    # Setup Redis storage for FSM
    storage = RedisStorage.from_url(settings.REDIS_URL)

    # Init bot
    bot = Bot(
        token=settings.BOT_TOKEN,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML)
    )

    dp = Dispatcher(storage=storage)

    # Register middlewares
    dp.update.middleware(DbSessionMiddleware())
    dp.message.middleware(UserActivityMiddleware())
    dp.message.middleware(RateLimitMiddleware())
    dp.message.middleware(AntiSpamMiddleware())

    # Include routers
    dp.include_router(main_router)

    # Set bot commands
    from aiogram.types import BotCommand
    await bot.set_my_commands([
        BotCommand(command="start", description="Botu başlat"),
        BotCommand(command="stats", description="[Admin] Statistika"),
        BotCommand(command="block", description="[Admin] İstifadəçini blokla"),
        BotCommand(command="unblock", description="[Admin] İstifadəçini aktiv et"),
        BotCommand(command="user", description="[Admin] İstifadəçi məlumatları"),
    ])

    logger.info("✅ Bot uğurla başladıldı!")

    # Start polling
    try:
        await dp.start_polling(bot, allowed_updates=dp.resolve_used_update_types())
    finally:
        await bot.session.close()
        logger.info("Bot dayandırıldı.")


if __name__ == "__main__":
    asyncio.run(main())

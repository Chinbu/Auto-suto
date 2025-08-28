import asyncio
import logging
from aiogram import Bot, Dispatcher
from aiogram.enums import ParseMode

from .config import BOT_TOKEN
from .handlers import (
    start,
    help,
    status,
    admin,
    search,
    premium_admin,
    premium_user,
)
from .db.database import async_session_maker
from .middlewares.db import DbSessionMiddleware
from .middlewares.subscribe import ForceSubscribeMiddleware
from .scheduler import check_premium_expiry


async def main():
    bot = Bot(token=BOT_TOKEN, parse_mode=ParseMode.HTML)
    dp = Dispatcher()

    dp.update.middleware(DbSessionMiddleware(session_pool=async_session_maker))

    status.router.message.middleware(ForceSubscribeMiddleware())
    search.router.message.middleware(ForceSubscribeMiddleware())

    dp.include_router(admin.router)
    dp.include_router(premium_admin.router)
    dp.include_router(premium_user.router)
    dp.include_router(start.router)
    dp.include_router(help.router)
    dp.include_router(status.router)
    dp.include_router(search.router)

    asyncio.create_task(check_premium_expiry(bot, async_session_maker))

    await dp.start_polling(bot)


if __name__ == "__main__":
    logging.basicConfig(
        level=logging.INFO, format="%(asctime)s - %(levelname)s - %(name)s - %(message)s"
    )
    asyncio.run(main())

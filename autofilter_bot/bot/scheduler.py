import asyncio
import logging
from aiogram import Bot
from sqlalchemy.ext.asyncio import async_sessionmaker

from .db.requests import get_expiring_users, get_expired_users, revoke_premium
from .config import ADMIN_CHANNEL_ID


async def check_premium_expiry(bot: Bot, session_maker: async_sessionmaker):
    """A background task that periodically checks for expiring and expired premium users."""
    while True:
        logging.info("Scheduler: Checking for premium expirations...")
        try:
            async with session_maker() as session:
                # Handle users whose premium expires within 3 days
                expiring_users = await get_expiring_users(session)
                for user in expiring_users:
                    try:
                        await bot.send_message(
                            user.id,
                            f"Your premium subscription is expiring in less than 3 days, on {user.premium_until.strftime('%Y-%m-%d %H:%M')}."
                        )
                        if ADMIN_CHANNEL_ID:
                            await bot.send_message(
                                ADMIN_CHANNEL_ID,
                                f"Reminder: User {user.full_name} ({user.id}) premium expires on {user.premium_until.strftime('%Y-%m-%d %H:%M')}.",
                            )
                    except Exception as e:
                        logging.error(
                            f"Could not send expiry reminder to user {user.id}: {e}"
                        )

                # Handle users whose premium has already expired
                expired_users = await get_expired_users(session)
                for user in expired_users:
                    await revoke_premium(session, user.id)
                    logging.info(f"Revoked premium for expired user {user.id}")
                    try:
                        await bot.send_message(
                            user.id, "Your premium subscription has expired."
                        )
                        if ADMIN_CHANNEL_ID:
                            await bot.send_message(
                                ADMIN_CHANNEL_ID,
                                f"User {user.full_name} ({user.id}) premium has expired and was revoked.",
                            )
                    except Exception as e:
                        logging.error(
                            f"Could not send expiry notification to user {user.id}: {e}"
                        )

        except Exception as e:
            logging.error(f"An error occurred in the scheduler task: {e}")

        # Wait for 6 hours before the next check
        await asyncio.sleep(6 * 60 * 60)

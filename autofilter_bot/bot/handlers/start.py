from aiogram import Router, Bot
from aiogram.filters import CommandStart
from aiogram.types import Message
from sqlalchemy.ext.asyncio import AsyncSession

from ..db.requests import upsert_user
from ..redis_client import consume_verify_token, set_verified_a, set_verified_b
from ..file_sender import send_file

router = Router()

# Handler for /start without any payload
@router.message(CommandStart(deep_link=False))
async def start_handler(message: Message, db_session: AsyncSession):
    await upsert_user(db_session, message.from_user)
    welcome_message = (
        "<b>Welcome to the Auto-Filter Bot!</b>\n\n"
        "I can help you find files stored in our database channel.\n\n"
        "<b>Available commands:</b>\n"
        "/search &lt;query&gt; - Search for a file.\n"
        "/status - Check your current verification and premium status.\n"
        "/plans - View available premium plans.\n"
        "/help - Show this help message again.\n\n"
        "To get started, you might need to join our database channel and verify yourself. "
        "Use /status to see what you need to do next!"
    )
    await message.answer(welcome_message)

# Handler for /start with a deep-link payload
@router.message(CommandStart(deep_link=True))
async def start_deeplink_handler(message: Message, bot: Bot, db_session: AsyncSession):
    await upsert_user(db_session, message.from_user)

    payload = message.text.split(maxsplit=1)[1]
    if not payload.startswith("verify_"):
        await message.answer("Welcome! I don't recognize this link's purpose.")
        return

    token = payload.split("_", 1)[1]
    token_data = await consume_verify_token(token)

    if not token_data:
        await message.answer("This verification link is invalid or has expired. Please try requesting the file again.")
        return

    user_id_str, file_db_id_str, shortener_type = token_data.split(":")
    user_id, file_db_id = int(user_id_str), int(file_db_id_str)

    if user_id != message.from_user.id:
        await message.answer("This verification link was not intended for you.")
        return

    if shortener_type == "A":
        await set_verified_a(user_id)
        await message.answer(
            "✅ <b>Verification Step 1 Complete!</b>\n\n"
            "Now, please go back and click the button for the file you wanted again to complete the final step."
        )
    elif shortener_type == "B":
        await set_verified_b(user_id)
        await message.answer(
            "✅ <b>Verification Complete!</b>\n\n"
            "You now have direct access to files for the next 12 hours.\n"
            "Here is your file:"
        )
        await send_file(bot, message.chat.id, db_session, file_db_id)

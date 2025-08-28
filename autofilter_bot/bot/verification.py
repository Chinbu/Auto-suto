import secrets
from aiogram import Bot
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

from .config import (
    SHORTENER_A_API_URL,
    SHORTENER_A_API_KEY,
    SHORTENER_B_API_URL,
    SHORTENER_B_API_KEY,
)
from .redis_client import create_verify_token
from .shortener import shorten_link


async def start_verification(
    bot: Bot, user_id: int, file_db_id: int, shortener_type: str
):
    """
    Initiates the verification process for a user for a specific shortener.
    """
    token = secrets.token_urlsafe(16)
    # Store the token with user and file info, to be retrieved upon successful verification
    await create_verify_token(token, user_id, file_db_id, shortener_type)

    bot_info = await bot.get_me()
    deep_link = f"https://t.me/{bot_info.username}?start=verify_{token}"

    if shortener_type == "A":
        api_url = SHORTENER_A_API_URL
        api_key = SHORTENER_A_API_KEY
        # TODO: Replace with admin-editable tutorial page from DB
        tutorial_link = "https://example.com/shortener_a_tutorial"
    elif shortener_type == "B":
        api_url = SHORTENER_B_API_URL
        api_key = SHORTENER_B_API_KEY
        # TODO: Replace with admin-editable tutorial page from DB
        tutorial_link = "https://example.com/shortener_b_tutorial"
    else:
        # Should not happen
        return

    shortened_url = await shorten_link(api_url, api_key, deep_link)

    if not shortened_url:
        await bot.send_message(
            user_id,
            "Could not create a verification link. The shortener service might be down. "
            "Please try again later or contact an admin.",
        )
        return

    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="➡️ Verify Now ⬅️", url=shortened_url)],
            [InlineKeyboardButton(text="❓ How to Verify?", url=tutorial_link)],
        ]
    )

    await bot.send_message(
        user_id,
        f"<b>🚨 Verification Required (Step {shortener_type}) 🚨</b>\n\n"
        "To get your file, you need to complete a quick verification step.\n"
        "Click the button below and follow the instructions on the page.",
        reply_markup=keyboard,
    )

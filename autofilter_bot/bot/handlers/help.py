from aiogram import Router
from aiogram.filters import Command
from aiogram.types import Message

router = Router()

@router.message(Command("help"))
async def help_handler(message: Message):
    help_message = (
        "<b>Here's a quick guide to the bot's commands:</b>\n\n"
        "/start - Show the welcome message.\n"
        "/search &lt;query&gt; - Search for a file in our database.\n"
        "/status - Check your current verification and premium status.\n"
        "/plans - View and choose from available premium plans.\n"
        "/verify - Start the verification process if required.\n"
        "/help - Show this help message again.\n\n"
        "If you encounter any issues, please contact an admin."
    )
    await message.answer(help_message)

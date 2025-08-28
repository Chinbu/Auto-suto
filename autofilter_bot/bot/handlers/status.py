from aiogram import Router
from aiogram.filters import Command
from aiogram.types import Message

router = Router()

@router.message(Command("status"))
async def status_handler(message: Message):
    # This is a placeholder. In the future, this will fetch real data.
    status_message = (
        "<b>Your Current Status:</b>\n\n"
        "<b>Verification:</b> Not Verified\n"
        "<b>Premium:</b> No Active Plan\n\n"
        "<i>This is a static message for now. Functionality to check your real status will be added soon.</i>"
    )
    await message.answer(status_message)

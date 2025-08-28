from aiogram import Bot
from sqlalchemy.ext.asyncio import AsyncSession

from bot.db.requests import get_file_by_id

async def send_file(bot: Bot, chat_id: int, db_session: AsyncSession, file_db_id: int):
    """A helper function to fetch file info and send it."""
    file_info = await get_file_by_id(db_session, file_db_id)
    if not file_info:
        await bot.send_message(chat_id, "Sorry, this file is no longer available.")
        return

    try:
        if file_info.file_type == 'video':
            await bot.send_video(chat_id, video=file_info.file_id, caption=file_info.caption)
        elif file_info.file_type == 'document':
            await bot.send_document(chat_id, document=file_info.file_id, caption=file_info.caption)
        elif file_info.file_type == 'audio':
            await bot.send_audio(chat_id, audio=file_info.file_id, caption=file_info.caption)
    except Exception as e:
        await bot.send_message(chat_id, f"Could not send file.\nError: {e}")

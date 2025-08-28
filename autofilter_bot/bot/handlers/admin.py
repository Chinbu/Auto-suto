from aiogram import Router, F
from aiogram.types import Message, InlineKeyboardMarkup, InlineKeyboardButton, CallbackQuery
from sqlalchemy.ext.asyncio import AsyncSession

from ..db.requests import is_admin, add_file, confirm_file_rights

router = Router()


@router.message((F.video | F.document | F.audio) & F.chat.type == "private")
async def file_handler(message: Message, db_session: AsyncSession):
    if not await is_admin(db_session, message.from_user.id):
        return

    file_db_id = await add_file(db_session, message)
    if not file_db_id:
        await message.reply("Could not process this file.")
        return

    keyboard = InlineKeyboardMarkup(inline_keyboard=[[
        InlineKeyboardButton(
            text="Confirm Rights",
            callback_data=f"confirm_rights:{file_db_id}"
        )
    ]])

    await message.reply(
        "File added to the database with pending status.\n"
        "Please confirm you have the rights to distribute this file.",
        reply_markup=keyboard
    )


@router.callback_query(F.data.startswith("confirm_rights:"))
async def confirm_rights_handler(callback: CallbackQuery, db_session: AsyncSession):
    if not await is_admin(db_session, callback.from_user.id):
        await callback.answer("This action is for admins only.", show_alert=True)
        return

    file_db_id = int(callback.data.split(":")[1])

    await confirm_file_rights(db_session, file_db_id)

    await callback.message.edit_text(
        "Rights confirmed. The file is now available for users to search."
    )
    await callback.answer("Confirmed!")

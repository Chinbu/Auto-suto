from aiogram import Router, F, Bot
from aiogram.filters import Command
from aiogram.types import Message, InlineKeyboardMarkup, InlineKeyboardButton, CallbackQuery
from sqlalchemy.ext.asyncio import AsyncSession

from ..db.requests import search_files, get_file_by_id, is_premium_user
from ..redis_client import is_verified_a, is_verified_b
from ..verification import start_verification
from ..tmdb import search_tmdb, get_tmdb_details, IMAGE_BASE_URL
from ..file_sender import send_file

router = Router()


@router.message(Command("search"))
async def search_command_handler(message: Message, db_session: AsyncSession):
    query = message.text.split(maxsplit=1)[1] if len(message.text.split()) > 1 else ""
    if not query:
        await message.reply("Please provide a search query. Usage: /search <query>")
        return

    tmdb_results = await search_tmdb(query)
    if tmdb_results:
        keyboard_buttons = []
        for item in tmdb_results[:5]:
            media_type = item.get("media_type")
            title = item.get("title") or item.get("name")
            year = (item.get("release_date") or item.get("first_air_date", "")).split("-")[0]
            button_text = f"{title} ({year}) - {media_type.upper()}"
            callback_data = f"tmdb_select:{item.get('id')}:{media_type}"
            keyboard_buttons.append([InlineKeyboardButton(text=button_text, callback_data=callback_data)])

        if keyboard_buttons:
            keyboard = InlineKeyboardMarkup(inline_keyboard=keyboard_buttons)
            await message.reply("I found these on TMDB, please select one:", reply_markup=keyboard)
            return

    await local_search(message, db_session, query)


async def local_search(message: Message, db_session: AsyncSession, query: str):
    files = await search_files(db_session, query)
    if not files:
        await message.reply("No files found matching your query.")
        return

    keyboard_buttons = []
    for file in files:
        button_text = f"[{file.file_type.upper()}] {file.file_name or 'No Name'}"
        callback_data = f"get_file:{file.id}"
        keyboard_buttons.append([InlineKeyboardButton(text=button_text, callback_data=callback_data)])

    keyboard = InlineKeyboardMarkup(inline_keyboard=keyboard_buttons)
    await message.reply("I found these files in the local database:", reply_markup=keyboard)


@router.callback_query(F.data.startswith("tmdb_select:"))
async def tmdb_select_handler(callback: CallbackQuery, db_session: AsyncSession):
    _, tmdb_id, media_type = callback.data.split(":")
    tmdb_id = int(tmdb_id)

    details = await get_tmdb_details(tmdb_id, media_type)
    if not details:
        await callback.answer("Could not fetch details from TMDB.", show_alert=True)
        return

    title = details.get("title") or details.get("name")
    overview = details.get("overview", "No overview available.")
    poster_path = details.get("poster_path")

    caption = f"<b>{title}</b>\n\n{overview}"

    files = await search_files(db_session, title)

    keyboard_buttons = []
    if files:
        for file in files:
            button_text = f"[{file.file_type.upper()}] {file.file_name or 'No Name'}"
            callback_data = f"get_file:{file.id}"
            keyboard_buttons.append([InlineKeyboardButton(text=button_text, callback_data=callback_data)])
    else:
        keyboard_buttons.append([InlineKeyboardButton(text="No local files found", callback_data="no_op")])

    keyboard = InlineKeyboardMarkup(inline_keyboard=keyboard_buttons)

    if poster_path:
        poster_url = f"{IMAGE_BASE_URL}{poster_path}"
        await callback.message.answer_photo(poster_url, caption=caption, reply_markup=keyboard)
    else:
        await callback.message.answer(caption, reply_markup=keyboard)

    await callback.answer()


@router.callback_query(F.data.startswith("get_file:"))
async def get_file_handler(callback: CallbackQuery, bot: Bot, db_session: AsyncSession):
    user_id = callback.from_user.id
    file_db_id = int(callback.data.split(":")[1])

    if await is_premium_user(db_session, user_id):
        await send_file(bot, user_id, db_session, file_db_id)
        await callback.answer()
        return

    if await is_verified_b(user_id):
        await send_file(bot, user_id, db_session, file_db_id)
        await callback.answer()
        return

    if await is_verified_a(user_id):
        await start_verification(bot, user_id, file_db_id, "B")
        await callback.answer("Please complete the second verification step.", show_alert=True)
        return

    await start_verification(bot, user_id, file_db_id, "A")
    await callback.answer("Please complete the verification step.", show_alert=True)


@router.callback_query(F.data == "no_op")
async def no_op_handler(callback: CallbackQuery):
    await callback.answer()

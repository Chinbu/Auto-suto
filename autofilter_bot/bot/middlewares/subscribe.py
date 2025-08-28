from typing import Callable, Dict, Any, Awaitable
from aiogram import BaseMiddleware, Bot
from aiogram.types import TelegramObject, Message, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.exceptions import TelegramBadRequest

from ..config import DATABASE_CHANNEL_ID

class ForceSubscribeMiddleware(BaseMiddleware):
    async def __call__(
        self,
        handler: Callable[[TelegramObject, Dict[str, Any]], Awaitable[Any]],
        event: Message,
        data: Dict[str, Any],
    ) -> Any:
        if not isinstance(event, Message) or not DATABASE_CHANNEL_ID:
            return await handler(event, data)

        bot: Bot = data["bot"]
        user_id = event.from_user.id

        is_member = False
        try:
            member = await bot.get_chat_member(chat_id=DATABASE_CHANNEL_ID, user_id=user_id)
            if member.status in ["member", "administrator", "creator"]:
                is_member = True
        except TelegramBadRequest as e:
            if "user not found" in e.message:
                is_member = False
            else:
                # Bot is not an admin in the channel or channel ID is wrong
                # We can't check, so it's better to block and notify the user.
                await event.answer("Error: Could not verify channel membership. Please report this to an admin.")
                return

        if is_member:
            return await handler(event, data)
        else:
            # User is not a member, send a message with a join link.
            invite_link = None
            try:
                chat = await bot.get_chat(DATABASE_CHANNEL_ID)
                invite_link = chat.invite_link
                if not invite_link:
                    # This will work only if the bot is an admin
                    invite_link_obj = await bot.create_chat_invite_link(DATABASE_CHANNEL_ID, member_limit=1)
                    invite_link = invite_link_obj.invite_link
            except Exception:
                # Fallback for public channels if creating link fails
                try:
                    chat = await bot.get_chat(DATABASE_CHANNEL_ID)
                    if chat.username:
                        invite_link = f"https://t.me/{chat.username}"
                except Exception:
                    await event.answer("Error: Could not get a join link for the channel. Please contact an admin.")
                    return

            if not invite_link:
                 await event.answer("Error: Could not get a join link for the channel. Please contact an admin.")
                 return

            keyboard = InlineKeyboardMarkup(inline_keyboard=[
                [InlineKeyboardButton(text="➡️ Join Channel ⬅️", url=invite_link)],
                [InlineKeyboardButton(text="✅ I have joined ✅", callback_data="check_subscription")]
            ])
            await event.answer(
                "<b>You must join our channel to use me!</b>\n\n"
                "Please join the channel below and then click the 'I have joined' button.",
                reply_markup=keyboard
            )
            return # Block the handler from executing

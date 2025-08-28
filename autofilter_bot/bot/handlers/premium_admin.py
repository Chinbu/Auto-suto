import asyncio
from aiogram import Router, F, Bot
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from sqlalchemy.ext.asyncio import AsyncSession

from ..states import Broadcast
from ..db.requests import (
    is_admin,
    add_premium_plan,
    delete_premium_plan,
    grant_premium,
    count_total_users,
    count_premium_users,
    count_daily_joins,
    get_all_user_ids,
)

router = Router()
router.message.filter(F.chat.type == "private")


@router.message(Command("add_plan"))
async def add_plan_command(message: Message, db_session: AsyncSession):
    if not await is_admin(db_session, message.from_user.id):
        return

    try:
        parts = message.text.split(maxsplit=3)
        if len(parts) != 4:
            raise ValueError()
        _, title, price_str, days_str = parts
        price = float(price_str)
        valid_days = int(days_str)
    except ValueError:
        await message.reply(
            "<b>Invalid format.</b>\nUse: <code>/add_plan &lt;Title&gt; &lt;Price&gt; &lt;ValidDays&gt;</code>\n"
            "Example: <code>/add_plan Gold 10.00 30</code>"
        )
        return

    plan = await add_premium_plan(db_session, title, price, valid_days)
    await message.reply(
        f"✅ Successfully added new premium plan:\n\n"
        f"<b>ID:</b> {plan.id}\n"
        f"<b>Title:</b> {plan.title}\n"
        f"<b>Price:</b> {plan.price}\n"
        f"<b>Days:</b> {plan.valid_days}"
    )


@router.message(Command("del_plan"))
async def del_plan_command(message: Message, db_session: AsyncSession):
    if not await is_admin(db_session, message.from_user.id):
        return

    try:
        _, plan_id_str = message.text.split()
        plan_id = int(plan_id_str)
    except ValueError:
        await message.reply(
            "<b>Invalid format.</b>\nUse: <code>/del_plan &lt;PlanID&gt;</code>"
        )
        return

    success = await delete_premium_plan(db_session, plan_id)
    if success:
        await message.reply(f"✅ Successfully deleted plan with ID {plan_id}.")
    else:
        await message.reply(f"❌ Could not find a plan with ID {plan_id}.")


@router.callback_query(F.data.startswith("approve_payment:"))
async def approve_payment_handler(
    callback: CallbackQuery, bot: Bot, db_session: AsyncSession
):
    if not await is_admin(db_session, callback.from_user.id):
        await callback.answer("This action is for admins only.", show_alert=True)
        return

    _, user_id_str, plan_id_str = callback.data.split(":")
    user_id = int(user_id_str)
    plan_id = int(plan_id_str)

    success = await grant_premium(
        db_session, user_id, plan_id, callback.from_user.id
    )

    if success:
        await callback.message.edit_caption(
            caption=callback.message.caption
            + f"\n\n✅ Approved by {callback.from_user.full_name}",
            reply_markup=None,
        )
        try:
            await bot.send_message(
                user_id,
                "Congratulations! Your premium plan has been approved and is now active.",
            )
        except Exception:
            pass  # User might have blocked the bot
        await callback.answer("Payment approved!", show_alert=True)
    else:
        await callback.answer(
            "Failed to grant premium. User or plan not found.", show_alert=True
        )


@router.callback_query(F.data.startswith("reject_payment:"))
async def reject_payment_handler(
    callback: CallbackQuery, bot: Bot, db_session: AsyncSession
):
    if not await is_admin(db_session, callback.from_user.id):
        await callback.answer("This action is for admins only.", show_alert=True)
        return

    _, user_id_str = callback.data.split(":")
    user_id = int(user_id_str)

    await callback.message.edit_caption(
        caption=callback.message.caption
        + f"\n\n❌ Rejected by {callback.from_user.full_name}",
        reply_markup=None,
    )
    try:
        await bot.send_message(
            user_id,
            "Unfortunately, your recent payment submission was rejected. "
            "Please contact an admin if you believe this is a mistake.",
        )
    except Exception:
        pass  # User might have blocked the bot
    await callback.answer("Payment rejected!", show_alert=True)


@router.message(Command("stats"))
async def stats_command(message: Message, db_session: AsyncSession):
    if not await is_admin(db_session, message.from_user.id):
        return

    total_users = await count_total_users(db_session)
    premium_users = await count_premium_users(db_session)
    daily_joins = await count_daily_joins(db_session)

    text = (
        "<b>Bot Statistics</b>\n\n"
        f"👤 Total Users: {total_users}\n"
        f"⭐️ Active Premium Users: {premium_users}\n"
        f"📈 Users Joined Today: {daily_joins}\n"
    )
    await message.answer(text)


# --- Broadcast Handlers ---


@router.message(Command("broadcast"))
async def broadcast_command_start(
    message: Message, state: FSMContext, db_session: AsyncSession
):
    if not await is_admin(db_session, message.from_user.id):
        return
    await state.set_state(Broadcast.waiting_for_message)
    await message.answer(
        "Please send the message you want to broadcast. "
        "You can use formatting and attach media."
    )


@router.message(Broadcast.waiting_for_message)
async def broadcast_message_received(message: Message, state: FSMContext):
    await state.update_data(message_id=message.message_id, chat_id=message.chat.id)
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="Yes, send it", callback_data="confirm_broadcast"
                ),
                InlineKeyboardButton(
                    text="No, cancel", callback_data="cancel_broadcast"
                ),
            ]
        ]
    )
    await message.answer(
        "This is the message you're about to broadcast. Are you sure?",
        reply_markup=keyboard,
    )
    await state.set_state(Broadcast.waiting_for_confirmation)


@router.callback_query(Broadcast.waiting_for_confirmation, F.data == "cancel_broadcast")
async def broadcast_cancel(callback: CallbackQuery, state: FSMContext):
    await state.clear()
    await callback.message.edit_text("Broadcast cancelled.")
    await callback.answer()


@router.callback_query(
    Broadcast.waiting_for_confirmation, F.data == "confirm_broadcast"
)
async def broadcast_confirm(
    callback: CallbackQuery, bot: Bot, state: FSMContext, db_session: AsyncSession
):
    await callback.message.edit_text("Starting broadcast...")
    await callback.answer()

    user_data = await state.get_data()
    message_id = user_data.get("message_id")
    chat_id = user_data.get("chat_id")
    await state.clear()

    user_ids = await get_all_user_ids(db_session)

    total_users = len(user_ids)
    success_count = 0
    fail_count = 0

    for user_id in user_ids:
        try:
            await bot.copy_message(
                chat_id=user_id, from_chat_id=chat_id, message_id=message_id
            )
            success_count += 1
        except Exception:
            fail_count += 1
        await asyncio.sleep(0.1)  # To avoid hitting rate limits

    await callback.message.answer(
        f"<b>Broadcast Complete</b>\n\n"
        f"Sent to {success_count}/{total_users} users.\n"
        f"Failed for {fail_count} users (likely blocked the bot)."
    )

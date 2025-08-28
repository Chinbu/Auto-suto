from aiogram import Router, F, Bot
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from sqlalchemy.ext.asyncio import AsyncSession

from ..db.requests import get_all_plans, get_plan_by_id
from ..states import Payment
from ..config import ADMIN_CHANNEL_ID

router = Router()


@router.message(Command("plans"))
async def plans_command(message: Message, db_session: AsyncSession):
    plans = await get_all_plans(db_session)
    if not plans:
        await message.answer("There are currently no premium plans available.")
        return

    text = "<b>Available Premium Plans:</b>\n\n"
    keyboard_buttons = []
    for plan in plans:
        text += f"▫️ <b>{plan.title}</b> - ${plan.price:.2f} for {plan.valid_days} days\n"
        keyboard_buttons.append(
            [
                InlineKeyboardButton(
                    text=f"Buy {plan.title} Plan", callback_data=f"buy_plan:{plan.id}"
                )
            ]
        )

    keyboard = InlineKeyboardMarkup(inline_keyboard=keyboard_buttons)
    await message.answer(text, reply_markup=keyboard)


@router.callback_query(F.data.startswith("buy_plan:"))
async def buy_plan_callback(callback: CallbackQuery, state: FSMContext, db_session: AsyncSession):
    plan_id = int(callback.data.split(":")[1])
    plan = await get_plan_by_id(db_session, plan_id)
    if not plan:
        await callback.answer("This plan is no longer available.", show_alert=True)
        return

    payment_instructions = (
        f"<b>To activate the {plan.title} plan, please follow these steps:</b>\n\n"
        f"1. Pay <b>${plan.price:.2f}</b> to our UPI ID: <code>example@upi</code>\n"
        f"2. Take a screenshot of the successful payment.\n"
        f"3. Send the screenshot here in this chat.\n\n"
        "Your request will be reviewed by an admin shortly."
    )
    await callback.message.answer(payment_instructions)
    await state.set_state(Payment.waiting_for_screenshot)
    await state.update_data(plan_id=plan_id)
    await callback.answer()


@router.message(Payment.waiting_for_screenshot, F.photo)
async def screenshot_received(message: Message, bot: Bot, state: FSMContext, db_session: AsyncSession):
    if not ADMIN_CHANNEL_ID:
        await message.reply(
            "The payment approval system is not configured. Please contact an admin."
        )
        await state.clear()
        return

    user_data = await state.get_data()
    plan_id = user_data.get("plan_id")
    plan = await get_plan_by_id(db_session, plan_id) if plan_id else None

    caption = (
        f"<b>New Payment Submission</b>\n\n"
        f"<b>User:</b> {message.from_user.full_name} (<code>{message.from_user.id}</code>)\n"
        f"<b>Plan:</b> {plan.title if plan else 'Unknown'}"
    )

    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="Approve",
                    callback_data=f"approve_payment:{message.from_user.id}:{plan_id}",
                ),
                InlineKeyboardButton(
                    text="Reject",
                    callback_data=f"reject_payment:{message.from_user.id}",
                ),
            ]
        ]
    )

    try:
        await bot.send_photo(
            chat_id=ADMIN_CHANNEL_ID,
            photo=message.photo[-1].file_id,
            caption=caption,
            reply_markup=keyboard,
        )
        await message.reply(
            "Thank you! Your payment screenshot has been submitted for review. "
            "You will be notified once it's approved."
        )
    except Exception as e:
        await message.reply(f"Could not forward your screenshot to the admin channel. Please contact an admin directly. Error: {e}")

    await state.clear()

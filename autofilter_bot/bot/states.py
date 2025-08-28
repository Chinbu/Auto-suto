from aiogram.fsm.state import State, StatesGroup


class Payment(StatesGroup):
    waiting_for_screenshot = State()


class Broadcast(StatesGroup):
    waiting_for_message = State()
    waiting_for_confirmation = State()

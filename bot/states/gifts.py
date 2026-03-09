from aiogram.fsm.state import State, StatesGroup

class AddGift(StatesGroup):
    friend_id = State()
    name = State()
    description = State()
    msg_to_edit = State()
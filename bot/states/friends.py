from aiogram.fsm.state import State, StatesGroup

class AddFriend(StatesGroup):
    waiting_for_name = State()
    msg_to_edit = State()


from aiogram import Router, types, F
from aiogram.filters import Command
from aiogram.utils.keyboard import InlineKeyboardBuilder
from bot.db.requests import add_user

router = Router()

@router.message(Command('start'))
async def cmd_start(message: types.Message):
    await add_user(message.from_user.id, message.from_user.full_name)
    builder = InlineKeyboardBuilder()
    builder.button(text="Список друзей", callback_data="friends_list")
    builder.button(text="О боте", callback_data="help")
    builder.adjust(1)

    await message.answer(
        f"Привет, {message.from_user.full_name}!\n"
        f"Это бот для записи идей подарков\n\n",
        reply_markup = builder.as_markup()
    )

@router.callback_query(F.data == "back")
async def back(callback: types.CallbackQuery):
    builder = InlineKeyboardBuilder()
    builder.button(text="Список друзей", callback_data="friends_list")
    builder.button(text="О боте", callback_data="help")
    builder.adjust(1)

    await callback.message.edit_text(
        f"Привет, {callback.from_user.full_name}!\n"
        f"Это бот для записи идей подарков\n\n",
        reply_markup = builder.as_markup()
    )
    await callback.answer()

@router.callback_query(F.data == "help")
async def back(callback: types.CallbackQuery):
    builder = InlineKeyboardBuilder()
    builder.button(text="Вернуться назад", callback_data="back")
    builder.adjust(1)

    await callback.message.edit_text(
        f"Я твой персональный менеджер подарков\n\n"
        f"Я помогу тебе не забыть, что подарить близким. Просто добавь друга и записывай все идеи, которые приходят в голову!\n\n"
        f"Ты можешь:\n"
        f"- Добавлять друзей в список\n"
        f"- Записывать идею подарка с названием и его описанием\n"
        f"- Удалять то, что больше не актуально\n\n",
        reply_markup=builder.as_markup(),
    )
    await callback.answer()


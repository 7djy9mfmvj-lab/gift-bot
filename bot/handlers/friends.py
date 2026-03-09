from aiogram import Router, types, F
from aiogram.fsm.context import FSMContext
from aiogram.utils.keyboard import InlineKeyboardBuilder
from bot.db.requests import get_friends, add_friend, delete_friend
from bot.states.friends import AddFriend

router = Router()

@router.callback_query(F.data == "friends_list")
async def show_friends_list(callback: types.CallbackQuery, state: FSMContext):
    await state.clear()
    friends = await get_friends(callback.from_user.id)
    builder = InlineKeyboardBuilder()
    if friends:
        for friend in friends:
            builder.button(text=friend.name, callback_data=f"friend_{friend.id}")
        friend_text="Твои друзья:"
    else:
        friend_text="Еще не добавлен ни один друг"
    
    builder.button(text="Добавить друга", callback_data='add_friend')
    builder.button(text="Удалить друга", callback_data='delete_mode')
    builder.button(text="Вернуться назад", callback_data='back')

    builder.adjust(1)

    await callback.message.edit_text(friend_text, reply_markup=builder.as_markup())
    await callback.answer()

@router.callback_query(F.data == "delete_mode")
async def delete_friend_(callback: types.CallbackQuery, state: FSMContext):
    friends = await get_friends(callback.from_user.id)
    builder = InlineKeyboardBuilder()
    if not friends:
        await callback.answer("Список пуст, удалять некого!", show_alert=True)
        return

    for friend in friends:
        builder.button(text=f"{friend.name}", callback_data=f"del_{friend.id}")
    
    builder.button(text="Вернуться назад", callback_data='friends_list')
    builder.adjust(1)
    await callback.message.edit_text("Нажми на того, кого хочешь убрать из списка:",reply_markup=builder.as_markup())
    await callback.answer()

@router.callback_query(F.data.startswith("del_"))
async def delete_friend_(callback: types.CallbackQuery):
    builder = InlineKeyboardBuilder()
    friend_id = int(callback.data.split("_")[1])
    await delete_friend(friend_id)
    builder.adjust(1)
    builder.button(text="Вернуться назад", callback_data='friends_list')
    await callback.message.edit_text("Друг удален!", reply_markup=builder.as_markup())
    await callback.answer()

@router.callback_query(F.data == "add_friend")
async def add_friend_(callback: types.CallbackQuery, state: FSMContext):
    builder = InlineKeyboardBuilder()
    builder.button(text="Вернуться назад", callback_data='back')
    await state.set_state(AddFriend.waiting_for_name)
    await state.update_data(msg_to_edit=callback.message.message_id)
    await callback.message.edit_text("Введи имя:", reply_markup=builder.as_markup())
    await callback.answer()

@router.message(AddFriend.waiting_for_name)
async def add_friend_name(message: types.Message, state: FSMContext):
    data = await state.get_data()
    msg_id = data.get("msg_to_edit")
    
    name = message.text 
    await add_friend(message.from_user.id, name)
    await state.clear() 
    await message.delete()

    builder = InlineKeyboardBuilder()
    builder.button(text="К списку друзей", callback_data="friends_list")
    try:
        await message.bot.edit_message_text(
            chat_id=message.chat.id,
            message_id=msg_id,
            text=f"Друг **{name}** успешно добавлен!",
            reply_markup=builder.as_markup(),
            parse_mode="Markdown"
        )
    except:
        await message.answer(f"Друг **{name}** добавлен!", reply_markup=builder.as_markup())
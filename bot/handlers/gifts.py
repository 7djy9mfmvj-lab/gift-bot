from aiogram import Router, types, F
from aiogram.fsm.context import FSMContext
from aiogram.utils.keyboard import InlineKeyboardBuilder
from bot.db.requests import get_gifts, get_friend, add_gift, delete_gift, get_gift
from bot.states.gifts import AddGift

router = Router()

@router.callback_query(F.data.startswith("friend_"))
async def show_gifts_list(callback: types.CallbackQuery, state: FSMContext):
    await state.clear()
    friend_id = int(callback.data.split("_")[1])
    friend = await get_friend(friend_id)
    gifts = await get_gifts(friend_id)
    builder = InlineKeyboardBuilder()
    if gifts:
        for gift in gifts:
            builder.button(text=gift.name, callback_data=f"gift_info_{gift.id}")
        msg_text= f"Подарки для {friend.name}"
    else:
        msg_text = f"У {friend.name} пока нет идей для подарков."
    
    builder.button(text="Добавить подарок", callback_data=f"addgift_{friend_id}"),
    builder.button(text="Удалить подарок", callback_data=f"delgift_mode_{friend_id}")
    builder.button(text="Вернуться назад", callback_data="friends_list")
    builder.adjust(1)

    await callback.message.edit_text(msg_text, reply_markup=builder.as_markup())

@router.callback_query(F.data.startswith("addgift_"))
async def add_gift_(callback: types.CallbackQuery, state: FSMContext):
    builder = InlineKeyboardBuilder()
    friend_id = int(callback.data.split("_")[1])
    await state.set_state(AddGift.name)
    builder.adjust(1)
    await state.update_data(friend_id=friend_id, msg_to_edit=callback.message.message_id)
    builder.button(text="Вернуться назад", callback_data="friends_list")
    await callback.message.edit_text("Введите название подарка", reply_markup=builder.as_markup())

@router.message(AddGift.name)
async def text_name(message: types.Message, state: FSMContext):
    await state.update_data(name=message.text)
    data = await state.get_data()
    await message.delete()
    await state.set_state(AddGift.description)
    builder = InlineKeyboardBuilder()
    builder.button(text="Вернуться назад", callback_data=f"friend_{data['friend_id']}")
    builder.button(text="Сохранить подарок без описания", callback_data=f"save_no_desc_{data['friend_id']}")
    builder.adjust(1)
    await message.bot.edit_message_text(chat_id=message.chat.id, message_id=data["msg_to_edit"],
    text=f"Теперь введи описание для {message.text}:",reply_markup=builder.as_markup())                                  

@router.message(AddGift.description)
async def text_description(message: types.Message, state: FSMContext):
    data = await state.get_data()
    await add_gift(data["friend_id"], data["name"], message.text)
    await message.delete()
    await state.clear()
    builder = InlineKeyboardBuilder()
    builder.adjust(1)
    builder.button(text="Вернуться к списку", callback_data=f"friend_{data['friend_id']}")
    await message.bot.edit_message_text(
        chat_id=message.chat.id,
        message_id=data["msg_to_edit"],
        text=f"Подарок успешно сохранен!",
        reply_markup=builder.as_markup()
    )

@router.callback_query(F.data.startswith("save_no_desc_"))
async def save_without_description(callback: types.CallbackQuery, state: FSMContext):
    data = await state.get_data()
    await add_gift(data["friend_id"], data["name"], "Описание отсутствует")
    await state.clear()
    builder = InlineKeyboardBuilder()
    builder.button(text="Вернуться к списку", callback_data=f"friend_{data['friend_id']}")
    await callback.message.edit_text(
        text=f"Подарок успешно сохранен без описания!",
        reply_markup=builder.as_markup()
    )

@router.callback_query(F.data.startswith("gift_info_"))
async def show_gift_info(callback: types.CallbackQuery):
    gift_id = int(callback.data.split("_")[2])
    gift = await get_gift(gift_id)
    builder = InlineKeyboardBuilder()
    builder.adjust(1)
    builder.button(text="Вернуться назад", callback_data=f"friend_{gift.friend_id}")
    await callback.message.edit_text(text=f"{gift.name}\n\n{gift.description}", reply_markup=builder.as_markup())

@router.callback_query(F.data.startswith("delgift_mode_"))
async def delete_gift_mode(callback: types.CallbackQuery):
    friend_id = int(callback.data.split("_")[2])
    gifts = await get_gifts(friend_id)
    builder = InlineKeyboardBuilder()
    for gift in gifts:
        builder.button(text=f"{gift.name}", callback_data=f"confirm_delgift_{gift.id}")
    builder.button(text="Вернуться назад", callback_data=f"friend_{friend_id}")
    builder.adjust(1)
    await callback.message.edit_text("Какой подарок удалить?", reply_markup=builder.as_markup())

@router.callback_query(F.data.startswith("confirm_delgift_"))
async def delete_gift_(callback: types.CallbackQuery):
    gift_id = int(callback.data.split("_")[2])
    gift = await get_gift(gift_id)
    f_id = gift.friend_id
    await delete_gift(gift_id)
    await callback.message.edit_text("Подарок удален")
    builder = InlineKeyboardBuilder()
    builder.adjust(1)
    builder.button(text="Вернуться назад", callback_data=f"friend_{f_id}")
    await callback.message.edit_text("Подарок удален", reply_markup=builder.as_markup())
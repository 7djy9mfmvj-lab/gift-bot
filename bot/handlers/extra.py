from aiogram import Router, types

router = Router()

@router.message() 
async def global_cleaner(message: types.Message):
    if message.text == '/start':
        return 
    try:
        await message.delete()
    except Exception:
        pass
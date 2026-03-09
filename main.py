import asyncio
from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker

from bot.config import BOT_TOKEN, DATABASE_URL
from bot.handlers import start, friends, gifts, extra
from bot.db.models import Base
import bot.db.requests as db_requests

async def main():
    print("1. Запуск бота")
    
    engine = create_async_engine(DATABASE_URL)

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
        print("2. Таблицы созданы")
    
    async_session = async_sessionmaker(engine, expire_on_commit=False)
    db_requests.async_session=async_session

    bot=Bot(token=BOT_TOKEN)

    dp = Dispatcher()

    dp.include_router(start.router)
    dp.include_router(friends.router)
    dp.include_router(gifts.router)
    dp.include_router(extra.router)
    print("3. Бот запущен!")

    try:
        await dp.start_polling(bot)
    finally:
        await bot.session.close()
        await engine.dispose()
    
if __name__ == '__main__':
    asyncio.run(main())

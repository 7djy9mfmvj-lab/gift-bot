from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from bot.db.models import User, Friend, Gift 

async_session = None

async def get_user(tg_id: int):
    async with async_session() as session:
        result = await session.execute(select(User).where(User.tg_id == tg_id))
        return result.scalar_one_or_none()
    
async def add_user(tg_id: int, name: str):
    async with async_session() as session:
        user = await get_user(tg_id)
        if not user:
            user = User(tg_id=tg_id, name=name)
            session.add(user)
            await session.commit()
            return user
        return user
    
async def get_friends(tg_id: int):
    async with async_session() as session:
        user = await get_user(tg_id)
        if not user:
            return None
        result = await session.execute(select(Friend).where(Friend.user_id == user.id))
        return result.scalars().all()
    
async def get_friend(friend_id: int):
    async with async_session() as session:
        result = await session.execute(select(Friend).where(Friend.id == friend_id))
        return result.scalar_one_or_none()

async def add_friend(tg_id: int, name: str):
    async with async_session() as session:
        user = await get_user(tg_id)
        if not user:
            return None
        friend = Friend(name = name, user_id = user.id)
        session.add(friend)
        await session.commit()

async def delete_friend(friend_id: int):
    async with async_session() as session:
        friend = await get_friend(friend_id)
        if friend:
            await session.delete(friend)
            await session.commit()
            return True
        return False

async def get_gifts(friend_id: int):
    async with async_session() as session:
        result = await session.execute(select(Gift).where(Gift.friend_id == friend_id))
        return result.scalars().all()

async def get_gift(gift_id: int):
    async with async_session() as session:
        result = await session.execute(select(Gift).where(Gift.id == gift_id))
        return result.scalar_one_or_none()

async def add_gift(friend_id: int, name: str, description: str = ""):
    async with async_session() as session:
        gift = Gift(name=name, description=description,friend_id=friend_id)
        session.add(gift)
        await session.commit()

async def delete_gift(gift_id: int):
    async with async_session() as session:
        gift = await get_gift(gift_id)
        if gift:
            await session.delete(gift)
            await session.commit()
            return True
        return False

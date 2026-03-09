from sqlalchemy import Column, Integer,  String, BigInteger, Boolean, ForeignKey, Text
from sqlalchemy.orm import declarative_base, relationship

Base = declarative_base()

class User(Base):
    __tablename__ = 'users'
    id = Column(Integer, primary_key=True)
    tg_id = Column(BigInteger, unique=True, nullable=False)
    name = Column(String, nullable=False)
    friends = relationship("Friend", back_populates="user", cascade="all, delete-orphan")


class Friend(Base):
    __tablename__ = 'friends'
    id=Column(Integer, primary_key=True, nullable=False)
    name = Column(String, nullable=False)
    user_id=Column(Integer, ForeignKey('users.id'), nullable=False)
    user=relationship("User", back_populates="friends")
    gifts = relationship("Gift", back_populates="friend", cascade="all, delete-orphan")

class Gift(Base):
    __tablename__ = 'gifts'
    id=Column(Integer, primary_key=True, nullable=False)
    name = Column(String, nullable=False)
    description = Column(Text, nullable=False)
    is_purchased = Column(Boolean, default=False)
    friend_id = Column(Integer, ForeignKey('friends.id'), nullable=False)
    friend = relationship("Friend", back_populates="gifts")
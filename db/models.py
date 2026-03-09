from sqlalchemy import Column, Integer, String, DateTime, BigInteger
from sqlalchemy.orm import declarative_base
from datetime import datetime

# Barcha jadvallar uchun asos
Base = declarative_base()

# Taqiqlangan resurslar jadvali
class BannedResource(Base):
    __tablename__ = 'banned_resources'

    id = Column(Integer, primary_key=True, autoincrement=True)
    # Tozalangan o'zak (masalan: "kunuz", "yomon_kanal")
    identifier = Column(String, unique=True, index=True, nullable=False)
    # Qachon bazaga qo'shilgani
    added_at = Column(DateTime, default=datetime.utcnow)

class BotUser(Base):
    __tablename__ = 'bot_users'
    id = Column(Integer, primary_key=True, autoincrement=True)
    telegram_id = Column(BigInteger, unique=True, nullable=False)
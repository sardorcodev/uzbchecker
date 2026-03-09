from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from config import DB_URL
from db.models import Base

# Asinxron motor (engine) yaratamiz
engine = create_async_engine(DB_URL, echo=False)

# Ma'lumot qo'shish va o'qish uchun sessiya
async_session = sessionmaker(
    engine, class_=AsyncSession, expire_on_commit=False
)

# Bot ishga tushganda jadvallarni yaratuvchi funksiya
async def init_db():
    async with engine.begin() as conn:
        # Barcha modellarni bazada yaratish
        await conn.run_sync(Base.metadata.create_all)
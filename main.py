import asyncio
import logging
from aiogram import Bot, Dispatcher
from config import BOT_TOKEN
from db.database import init_db

# Routerlarni import qilamiz
from handlers.scan import scan_router
from handlers.admin import admin_router
from handlers.private import private_router
from handlers.group import group_router
from handlers.inline import inline_router


async def main():
    # Ma'lumotlar bazasini ishga tushiramiz (jadval yaratish)
    await init_db()
    logging.basicConfig(level=logging.INFO)
    
    bot = Bot(token=BOT_TOKEN)
    dp = Dispatcher()
    
    # Routerlarni Dispatcher'ga ulaymiz (Ro'yxatdan o'tkazamiz)
    dp.include_router(admin_router)
    dp.include_router(scan_router)       # <-- Skaner qismi private_router'dan TEPADA turishi kerak!
    dp.include_router(private_router)
    dp.include_router(group_router)
    dp.include_router(inline_router)
    
    print("Bot muvaffaqiyatli ishga tushdi va guruhlarni himoya qilishga tayyor...")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
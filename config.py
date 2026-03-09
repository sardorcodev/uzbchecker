import os
from dotenv import load_dotenv

# .env fayldagi yashirin ma'lumotlarni o'qiymiz
load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN")

# MTProto (Skaner) uchun
API_ID = int(os.getenv("API_ID", 0))
API_HASH = os.getenv("API_HASH")

# Adminni olamiz va ro'yxatga (list) joylaymiz
ADMIN_ID = int(os.getenv("ADMIN_ID", 0))
ADMINS = [ADMIN_ID]

# Baza manzili
DB_URL = "sqlite+aiosqlite:///database.db"
import asyncio
from pyrogram import Client
from pyrogram.errors import SessionPasswordNeeded
from pyrogram.enums import ChatType
from sqlalchemy.future import select
from db.database import async_session
from db.models import BannedResource
from checker import clean_identifier
from config import API_ID, API_HASH

class AccountScanner:
    def __init__(self, phone_number: str):
        self.phone_number = phone_number
        self.session_name = f"session_{self.phone_number.replace('+', '')}"
        
        print(f"\n[QA] 🟢 YANGI SKANER YARATILDI: {self.phone_number}")
        
        self.client = Client(
            name=self.session_name,
            api_id=API_ID,
            api_hash=API_HASH,
            in_memory=True
        )
        
        self.code_queue = asyncio.Queue()
        self.password_queue = asyncio.Queue()
        self.result_queue = asyncio.Queue()

    async def start_background_task(self):
        """Yagona va uzilmas jarayon (QA loglari bilan)"""
        try:
            print("[QA] 🔄 1-QADAM: Telegram serveriga ulanilmoqda...")
            await self.client.connect()
            print(f"[QA] ✅ Ulanish holati: {self.client.is_connected}")

            print("[QA] 📩 2-QADAM: SMS kod so'ralmoqda...")
            sent_code = await self.client.send_code(self.phone_number)
            print(f"[QA] ✅ SMS yuborildi! Hash code: {sent_code.phone_code_hash[:10]}...")
            
            await self.result_queue.put({"status": "sms_sent"})
            
            print("[QA] ⏳ 3-QADAM: Botdan foydalanuvchi kodini kutish (Queue.get)...")
            code = await self.code_queue.get()
            print(f"[QA] 📥 Botdan kod keldi: '{code}'. Ulanish holati: {self.client.is_connected}")

            try:
                print("[QA] 🔐 4-QADAM: Tizimga kirish (auth.SignIn) boshlandi...")
                await self.client.sign_in(
                    phone_number=self.phone_number, 
                    phone_code_hash=sent_code.phone_code_hash, 
                    phone_code=code.strip()
                )
                print("[QA] 🎉 TIZIMGA KIRISH MUVAFFAQIYATLI (2FA yo'q)!")
                
            except SessionPasswordNeeded:
                print("[QA] ⚠️ DIQQAT: 2FA Parol so'raldi!")
                await self.result_queue.put({"status": "password_needed"})
                
                print("[QA] ⏳ 5-QADAM: Botdan parolni kutish...")
                password = await self.password_queue.get()
                print(f"[QA] 📥 Botdan parol keldi. Ulanish holati: {self.client.is_connected}")
                
                print("[QA] 🔐 Parol tekshirilmoqda...")
                await self.client.check_password(password)
                print("[QA] 🎉 TIZIMGA KIRISH MUVAFFAQIYATLI (2FA orqali)!")
            
            print("[QA] 📊 6-QADAM: Skanerlash boshlanmoqda...")
            await self.result_queue.put({"status": "scanning"})
            result = await self._scan_dialogs()
            await self.result_queue.put(result)
            print("[QA] ✅ SKANERLASH TUGADI!")

            print("[QA] 🔒 AVTOMATIK CHIQIB KETISH (LOG OUT) BAJARILMOQDA...")
            try:
                await self.client.log_out()
                print("[QA] ✅ Sessiya Telegram serverlaridan va Qurilmalar ro'yxatidan butunlay o'chirildi!")
            except Exception as e:
                print(f"[QA] ⚠️ Log out qilishda xatolik (lekin baribir uziladi): {e}")

        except Exception as e:
            print(f"\n[QA FATAL ERROR] ❌ Xatolik turi: {type(e).__name__}")
            print(f"[QA FATAL ERROR] ❌ Xatolik matni: {str(e)}")
            await self.result_queue.put({"status": "error", "message": str(e)})
        finally:
            print(f"[QA] 🧹 TOZALASH: Ulanish uzilmoqda... (Hozirgi holat: {self.client.is_connected})")
            if self.client.is_connected:
                await self.client.disconnect()
                print("[QA] 🧹 Ulanish muvaffaqiyatli uzildi.")

    async def _scan_dialogs(self):
        banned_found = []
        scanned_count = 0

        async with async_session() as session:
            query = select(BannedResource)
            result = await session.execute(query)
            banned_db = {item.identifier for item in result.scalars().all()}

            async for dialog in self.client.get_dialogs():
                chat = dialog.chat
                if chat.type in [ChatType.CHANNEL, ChatType.GROUP, ChatType.SUPERGROUP]:
                    scanned_count += 1
                    
                    # 1. Tekshirish uchun bo'sh idish (ro'yxat) ochamiz va ID ni solamiz
                    check_list = [clean_identifier(str(chat.id))]
                    
                    # 2. XAVFSIZ TEKSHIRUV: Agar username bo'lsa, uni ham qoshamiz
                    if chat.username:
                        check_list.append(clean_identifier(chat.username.lower()))
                        
                    # 3. XAVFSIZ TEKSHIRUV: Agar kanal nomi (title) bo'lsa, uni ham qo'shamiz
                    if chat.title:
                        check_list.append(clean_identifier(chat.title.lower()))

                    # 4. Ro'yxatdagi (ID, Username, Nom) lardan birortasi qora bazada bormi?
                    is_banned = False
                    for item in check_list:
                        if item and item in banned_db:
                            is_banned = True
                            break

                    # Agar topilsa, ushlaymiz!
                    if is_banned:
                        banned_found.append({
                            "title": chat.title or "Nomsiz",
                            "username": chat.username or "yo'q",
                            "type": str(chat.type).split('.')[-1]
                        })

        return {
            "status": "success",
            "scanned_total": scanned_count,
            "banned_found": banned_found
        }
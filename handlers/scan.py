import asyncio
import html
from aiogram import Router, types, F
from aiogram.filters import StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, ReplyKeyboardRemove

from services.scanner import AccountScanner

scan_router = Router()
bot_scans = {}

class ScanState(StatesGroup):
    phone = State()
    code = State()
    password = State()

@scan_router.message(F.text == "🔍 Akkauntni Skanerlash")
async def start_scan_process(message: types.Message, state: FSMContext):
    print(f"\n[QA BOT] 🟢 /start_scan bosildi. User: {message.from_user.id}")
    
    # 🟢 DIQQAT: YANGI RANGLI TUGMA!
    keyboard = ReplyKeyboardMarkup(
        keyboard=[[
            KeyboardButton(
                text="📱 Raqamimni yuborish", 
                request_contact=True,
                style="success"  # <-- Mana shu joyi tugmani yashil qiladi!
            )
        ]],
        resize_keyboard=True,
        one_time_keyboard=True
    )
    
    await message.answer(
        "🛡 **Uz Safe Shield Skaneriga xush kelibsiz!**\n\n"
        "Skanerlashni boshlash uchun pastdagi tugma orqali telefon raqamingizni yuboring (yoki +998... shaklida yozing).",
        reply_markup=keyboard,
        parse_mode="Markdown"
    )
    await state.set_state(ScanState.phone)


@scan_router.message(StateFilter(ScanState.phone))
async def process_phone(message: types.Message, state: FSMContext):
    phone_number = message.contact.phone_number if message.contact else message.text
    if not phone_number.startswith("+"):
        phone_number = "+" + phone_number
        
    print(f"[QA BOT] 📱 Raqam qabul qilindi: {phone_number}")

    wait_msg = await message.answer("⏳ _Telegram serveriga ulanilmoqda..._", reply_markup=ReplyKeyboardRemove(), parse_mode="Markdown")
    
    scanner = AccountScanner(phone_number)
    bot_scans[message.from_user.id] = scanner
    
    asyncio.create_task(scanner.start_background_task())
    
    res = await scanner.result_queue.get()
    
    try: await wait_msg.delete()
    except Exception: pass
    
    if res.get("status") == "sms_sent":
        # DIQQAT: Foydalanuvchiga kodni qanday yozishni tushuntiramiz
        await message.answer(
            f"✅ **SMS kod yuborildi!**\n\n"
            f"⚠️ **MUHIM:** Telegram xavfsizlik qoidasiga ko'ra kodni nusxalab yuborish taqiqlangan!\n\n"
            f"Shuning uchun kodning oldiga **kod** so'zini qo'shib yozing.\n"
            f"👉 *Masalan: kod 12345*\n\n"
            f"*(Raqam: {phone_number})*", 
            parse_mode="Markdown"
        )
        await state.set_state(ScanState.code)
    else:
        await message.answer(f"❌ **Xatolik yuz berdi:**\n`{res.get('message')}`", parse_mode="Markdown")
        await state.clear()

@scan_router.message(StateFilter(ScanState.code))
async def process_code(message: types.Message, state: FSMContext):
    user_id = message.from_user.id
    raw_text = message.text.lower().strip()
    
    # --- YANGI QATTIQ NAZORAT (UX HIMOYA) ---
    # Agar foydalanuvchi faqat raqam yozgan bo'lsa (masalan: 12345)
    if raw_text.isdigit():
        await message.answer(
            "❌ <b>Noto'g'ri format!</b>\n\n"
            "Telegram xavfsizlik tizimi bloklab qo'ymasligi uchun kodni faqat raqam ko'rinishida yuborish taqiqlangan.\n\n"
            "Iltimos, kodning oldiga <b>kod</b> so'zini qo'shib yozing.\n"
            "👉 Masalan: <code>kod12345</code>",
            parse_mode="HTML"
        )
        return  # Shu yerda to'xtatamiz, kod pastga o'tmaydi va State o'zgarmaydi!
    
    # DIQQAT: Foydalanuvchi yozgan matndan "kod", bo'sh joy va chiziqlarni tozalab olamiz
    clean_code = raw_text.replace("kod", "").replace(" ", "").replace("-", "").strip()
    
    print(f"\n[QA BOT] 📩 Matn keldi: '{message.text}'. Toza kod: '{clean_code}'")
    
    if user_id not in bot_scans:
        await message.answer("❌ Sessiya eskirgan. Boshidan boshlang.")
        await state.clear()
        return

    wait_msg = await message.answer("⏳ _Kodni tekshirib, tizimga kirilmoqda..._", parse_mode="Markdown")
    scanner = bot_scans[user_id]
    
    # Orqa fondagi Pyrogram'ga faqat toza 5 xonali raqamni uzatamiz
    await scanner.code_queue.put(clean_code)
    
    res = await scanner.result_queue.get()
    print(f"[QA BOT] 📥 Skanerdan 2-javob keldi: {res}")
    
    try: await wait_msg.delete()
    except Exception: pass
    
    if res.get("status") == "password_needed":
        await message.answer("🔒 **Akkauntingizda 2-bosqichli parol (2FA) bor ekan.**\n\nIltimos, parolingizni yuboring.\n*(Xavfsizlik uchun yozishingiz bilan chatdan o'chiriladi)*", parse_mode="Markdown")
        await state.set_state(ScanState.password)
    elif res.get("status") == "scanning":
        scan_msg = await message.answer("✅ **Tizimga kirildi!**\n⏳ _Kanallar skaner qilinmoqda, kuting..._", parse_mode="Markdown")
        
        final_res = await scanner.result_queue.get()
        try: await scan_msg.delete()
        except Exception: pass
        
        await handle_scan_result(message, final_res)
        del bot_scans[user_id]
        await state.clear()
    else:
        await message.answer(f"❌ **Xatolik:**\n`{res.get('message')}`", parse_mode="Markdown")
        if user_id in bot_scans: del bot_scans[user_id]
        await state.clear()

@scan_router.message(StateFilter(ScanState.password))
async def process_password(message: types.Message, state: FSMContext):
    user_id = message.from_user.id
    print(f"\n[QA BOT] 🔐 Parol qabul qilindi Userdan: {user_id}")
    
    try: await message.delete() 
    except Exception: pass

    if user_id not in bot_scans:
        print("[QA BOT] ❌ XATOLIK: User bot_scans xotirasidan topilmadi (Parol bosqichida)!")
        await message.answer("❌ Sessiya eskirgan. Boshidan boshlang.")
        await state.clear()
        return

    wait_msg = await message.answer("⏳ _Parol tasdiqlanmoqda va skanerlanmoqda..._", parse_mode="Markdown")
    scanner = bot_scans[user_id]
    
    print("[QA BOT] ➡️ Parol Skanerning Queue'siga uzatilmoqda...")
    await scanner.password_queue.put(message.text)
    
    print("[QA BOT] ⏳ Skanerdan parol javobi kutilmoqda...")
    res = await scanner.result_queue.get()
    print(f"[QA BOT] 📥 Skanerdan 3-javob keldi: {res}")
    
    if res.get("status") == "scanning":
        print("[QA BOT] ⏳ Skanerdan Yakuniy Natija kutilmoqda (Paroldan keyin)...")
        final_res = await scanner.result_queue.get()
        print(f"[QA BOT] 📥 Skanerdan Yakuniy Natija keldi!")
        
        try: await wait_msg.delete()
        except Exception: pass
        await handle_scan_result(message, final_res)
    else:
        try: await wait_msg.delete()
        except Exception: pass
        await message.answer(f"❌ **Xatolik:**\n`{res.get('message')}`", parse_mode="Markdown")
        
    if user_id in bot_scans: del bot_scans[user_id]
    await state.clear()

async def handle_scan_result(message: types.Message, result: dict):
    if result.get("status") == "error":
        await message.answer(f"❌ <b>Xatolik:</b>\n<code>{result.get('message')}</code>", parse_mode="HTML")
        return

    total = result.get("scanned_total", 0)
    banned = result.get("banned_found", [])
    
    if not banned:
        text = f"✅ <b>Skanerlash muvaffaqiyatli yakunlandi!</b>\n\nJami {total} ta guruh va kanal tekshirildi.\nAkkauntingiz mutlaqo toza! 🛡"
    else:
        text = f"🔴 <b>DIQQAT! XAVFLI KANALLAR TOPILDI!</b>\n\nJami {total} ta resursdan {len(banned)} tasi taqiqlangan ro'yxatda bor:\n\n"
        for idx, item in enumerate(banned, 1):
            # HTML da belgilar xato bermasligi uchun xavfsiz holatga keltiramiz
            safe_title = html.escape(item['title'])
            text += f"{idx}. {safe_title} (@{item['username']})\n"
        text += "\n<i>Iltimos, darhol ushbu guruhlardan chiqib keting!</i>"

    # parse_mode="Markdown" ni HTML ga o'zgartirdik
    await message.answer(text, parse_mode="HTML")
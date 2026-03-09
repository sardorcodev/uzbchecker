import asyncio
from aiogram import Router, F, types
from aiogram.exceptions import TelegramBadRequest
from checker import check_link

group_router = Router()

# Router faqat guruhlardagi xabarlarni ushlashi uchun filtr
group_router.message.filter(F.chat.type.in_({"group", "supergroup"}))

@group_router.message()
async def process_group_message(message: types.Message):
    # Matn bo'lmasa (masalan, faqat rasm), tekshirishni to'xtatamiz
    text = message.text or message.caption
    if not text:
        return
        
    is_banned = await check_link(text)
    
    if is_banned:
        # 1. XABARNI XAVFSIZ O'CHIRISH (Crash bo'lmaydi)
        try:
            await message.delete()
        except TelegramBadRequest:
            # Agar bot guruhda admin bo'lmasa yoki xabar o'chirishga ruxsati bo'lmasa jimgina to'xtaydi
            return 
            
        # 2. Foydalanuvchini ogohlantirish
        user_mention = f"[{message.from_user.full_name}](tg://user?id={message.from_user.id})"
        warning_msg = await message.answer(
            f"🚫 {user_mention}, diqqat!\nSiz taqiqlangan resursga havola yubordingiz. Bu xabar o'chirildi.",
            parse_mode="Markdown"
        )
        
        # 3. AVTO-TOZALASH: 10 soniyadan so'ng ogohlantirishni ham o'chirish
        await asyncio.sleep(10)
        try:
            await warning_msg.delete()
        except TelegramBadRequest:
            pass
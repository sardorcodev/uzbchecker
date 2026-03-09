import hashlib
from aiogram import Router, types
from aiogram.types import InlineQueryResultArticle, InputTextMessageContent
from checker import check_link

# Inline so'rovlar uchun alohida router
inline_router = Router()

@inline_router.inline_query()
async def process_inline_query(inline_query: types.InlineQuery):
    # Foydalanuvchi yozgan matnni olamiz
    text = inline_query.query or ""
    
    # Agar foydalanuvchi bot nomidan keyin hali hech narsa yozmagan bo'lsa, hech narsa qaytarmaymiz
    if not text.strip():
        return
        
    is_banned = await check_link(text)
    
    if is_banned:
        title = "🔴 XAVFLI HAVOLA"
        description = "Bu resurs taqiqlanganlar ro'yxatida bor!"
        message_text = f"🚫 **DIQQAT!** \n\nSiz yubormoqchi bo'lgan resurs taqiqlanganlar ro'yxatida bor. U yerga kirmang!"
    else:
        title = "🟢 Xavfsiz"
        description = "Bazamizdan topilmadi."
        message_text = f"✅ **Hozircha xavfsiz.** \n\nUshbu resurs bizning taqiqlanganlar bazamizdan topilmadi."

    # Telegram natijani farqlashi uchun unikal ID kerak
    result_id = hashlib.md5(text.encode()).hexdigest()

    # Foydalanuvchi ustiga bosganda chatga yuboriladigan tayyor xabar shabloni
    item = InlineQueryResultArticle(
        id=result_id,
        title=title,
        description=description,
        input_message_content=InputTextMessageContent(
            message_text=message_text, 
            parse_mode="Markdown"
        )
    )

    # Natijani ekranga chiqarish (cache_time=1 bu javobni tez yangilanishi uchun)
    await inline_query.answer([item], cache_time=1)
from aiogram import Router, F, types
from aiogram.filters import CommandStart, StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton
from checker import check_link
from config import ADMINS
from aiogram.filters import Command

private_router = Router()
private_router.message.filter(F.chat.type == "private")

class SupportState(StatesGroup):
    waiting_for_message = State()

# --- ASOSIY MENYU ---
def get_main_menu():
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="🔍 Akkauntni Skanerlash"), KeyboardButton(text="📖 Qo'llanma")], # Qo'llanma shu yerga qo'shildi
            [KeyboardButton(text="ℹ️ Bot Haqida"), KeyboardButton(text="👨‍💻 Dasturchi haqida")],
            [KeyboardButton(text="🎧 Qo'llab-quvvatlash")]
        ],
        resize_keyboard=True
    )

@private_router.message(CommandStart())
async def start_cmd(message: types.Message, state: FSMContext):
    await state.clear()
    await message.answer(
        "Salom! Men xavfsizlik botiman. 🛡\n\n"
        "Siz o'zingizning Telegram akkauntingizni to'liq skanerlashingiz yoki "
        "menga shubhali kanal linkini tashlab tekshirib olishingiz mumkin.",
        reply_markup=get_main_menu()
    )

# --- 📖 QO'LLANMA (ROADMAP) BO'LIMI ---
@private_router.message(F.text == "📖 Qo'llanma")
@private_router.message(Command("help"))
async def user_guide(message: types.Message):
    guide_text = (
        "📚 <b>Uz Safe Shield — To'liq Ishlatish Qo'llanmasi</b>\n\n"
        "Ushbu bot orqali siz o'zingizni va yaqinlaringizni xavfli guruhlardan himoya qilishingiz mumkin. Botda <b>2 xil</b> tekshirish usuli mavjud:\n\n"
        "🔗 <b>1-USUL: Yakkalik tekshiruv (Eng oson)</b>\n"
        "Shubhali kanal yoki guruhni tekshirish uchun uning <i>linkini</i>, <i>@username</i> nomini yoki o'sha kanaldan biron xabarni botga <b>Forward</b> (uzatish) qilib yuboring.\n"
        "Bot uni bir soniyada Oliy Sud qora ro'yxatidan izlaydi va xavfsiz yoki xavfli ekanligini aytadi.\n\n"
        "🛡 <b>2-USUL: Akkauntni To'liq Skanerlash (Chuqur tekshiruv)</b>\n"
        "Bu usul siz a'zo bo'lgan barcha guruh va kanallarni yashirincha tekshirib chiqadi. Jarayon qadamlari:\n"
        "<b>1.</b> <code>🔍 Akkauntni Skanerlash</code> tugmasini bosing va raqamingizni yuboring.\n"
        "<b>2.</b> Telegramdan 5 xonali SMS kod keladi.\n"
        "<b>3. ⚠️ ENG MUHIMI:</b> Kodni yuborayotganda oldiga <b>kod</b> so'zini yozishni unutmang! (<i>Masalan: <code>kod12345</code></i>). Aks holda Telegram xavfsizlik tizimi sizni bloklaydi.\n"
        "<b>4.</b> Agar akkauntingizda 2-bosqichli parol (2FA) bo'lsa, uni ham kiritasiz.\n"
        "<b>5.</b> Bot barcha kanallaringizni tekshirib, xavflilarini ro'yxat qilib beradi. Ulardan zudlik bilan chiqib keting!\n\n"
        "🔐 <b>Xavfsizlik kafolati:</b> Sizning kodingiz va parolingiz serverda saqlanmaydi, skanerlash tugashi bilan xotiradan butunlay o'chiriladi.\n\n"
        "Agar bot tekshirgandan so'ng bu botdan shubhalansangiz, Qurilmalar bo'limidan barcha faol sessiyalarni yakunlashingiz mumkin. Shunda botning akkauntingizga kirish huquqi butunlay yo'qoladi.\n\n"
        "📌 <b>DIQQAT:</b> Agar sizda skanerlash jarayonida biron muammo yuzaga kelsa yoki qandaydir savolingiz bo'lsa, <code>🎧 Qo'llab-quvvatlash</code> bo'limiga o'tib, murojaat qiling. Biz har doim yordam berishga tayyormiz!"

    )
    await message.answer(guide_text, parse_mode="HTML")

@private_router.message(F.text == "ℹ️ Bot Haqida")
async def about_bot(message: types.Message):
    about_text = (
        "🛡 <b>Uz Safe Shield — Telegram Xavfsizlik Skaneri</b>\n\n"
        "🎯 <b>Loyiha maqsadi:</b>\n"
        "Foydalanuvchilarni bilib-bilmay taqiqlangan, ekstremistik yoki xavfli guruhlarga a'zo bo'lib qolishidan himoya qilish.\n\n"
        "🔒 <b>Maxfiylik ва Xavfsizlik (Zero-Trust):</b>\n"
        "• Bot hech qanday shaxsiy yozishmalaringizni o'qimaydi.\n"
        "• Tizim faqat siz a'zo bo'lgan kanallar ID-sini qora ro'yxat bilan solishtiradi.\n"
        "• Siz kiritgan SMS kod va 2FA parollar serverda saqlanmaydi, jarayon tugashi bilan xotiradan to'liq o'chirib tashlanadi.\n\n"
        "🌐 <b>Versiya:</b> 1.0.0 (BETA)"
    )
    await message.answer(about_text, parse_mode="HTML")

@private_router.message(F.text == "👨‍💻 Dasturchi haqida")
async def about_developer(message: types.Message):
    dev_text = (
        "👋 <b>Salom, men Sardorman! (@sardorcodev)</b>\n\n"
        "Men ushbu xavfsizlik botining asoschisiman. Dasturlashga, xususan, <b>kiberxavfsizlik</b>, <b>kompyuter tarmoqlari</b> hamda <b>veb-dasturlashga</b> juda qiziqaman.\n\n"
        "💡 <b>Mening maqsadim:</b> Jamiyatga va insonlarga foydasi tegadigan, real muammolarni hal qiluvchi xavfsiz axborot tizimlarini yaratish.\n\n"
        "🤝 <b>Men bilan bog'lanish yoki loyihalarimni kuzatish uchun:</b>\n"
        "💬 Telegram: @sardorcodev\n"
        "🐈‍⬛ GitHub: github.com/sardorcodev\n"
        "💼 LinkedIn: linkedin.com/in/sardorcodev\n"
        "▶️ YouTube: youtube.com/@sardorcodev"
    )
    links_keyboard = types.InlineKeyboardMarkup(inline_keyboard=[
        [types.InlineKeyboardButton(text="💬 Bog'lanish", url="https://t.me/sardorcodev")],
        [types.InlineKeyboardButton(text="🐈‍⬛ GitHub", url="https://github.com/sardorcodev")]
    ])
    await message.answer(dev_text, parse_mode="HTML", reply_markup=links_keyboard)

@private_router.message(F.text == "🎧 Qo'llab-quvvatlash")
async def support_center_start(message: types.Message, state: FSMContext):
    cancel_keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="❌ Bekor qilish", callback_data="cancel_support")]
    ])
    await message.answer(
        "🎧 <b>Qo'llab-quvvatlash markaziga xush kelibsiz!</b>\n\n"
        "Tizim ishlashida xatolik topdingizmi yoki qandaydir taklifingiz bormi? "
        "Shunchaki xabaringizni yozib yuboring, biz uni to'g'ridan-to'g'ri adminga yetkazamiz 👇",
        parse_mode="HTML",
        reply_markup=cancel_keyboard
    )
    await state.set_state(SupportState.waiting_for_message)

@private_router.callback_query(F.data == "cancel_support", StateFilter(SupportState.waiting_for_message))
async def cancel_support_action(call: types.CallbackQuery, state: FSMContext):
    try: await call.message.delete()
    except: pass
    await state.clear()
    await call.message.answer("Bekor qilindi.", reply_markup=get_main_menu())
    await call.answer()

@private_router.message(StateFilter(SupportState.waiting_for_message))
async def receive_support_message(message: types.Message, state: FSMContext):
    # Menyudagi barcha tugmalardan himoya (Qo'llanma tugmasi ham qo'shildi)
    if message.text in ["🔍 Akkauntni Skanerlash", "📖 Qo'llanma", "ℹ️ Bot Haqida", "👨‍💻 Dasturchi haqida", "🎧 Qo'llab-quvvatlash"]:
        await message.answer("❌ Iltimos, menyu tugmalarini bosmasdan, murojaatingiz matnini yozib yuboring.")
        return

    for admin_id in ADMINS:
        try:
            await message.bot.send_message(
                chat_id=admin_id,
                text=f"📨 <b>Yangi murojaat!</b>\n"
                     f"👤 User: <a href='tg://user?id={message.from_user.id}'>{message.from_user.first_name}</a>\n"
                     f"🆔 ID: <code>{message.from_user.id}</code>\n"
                     f"@{message.from_user.username or 'Username_yoq'}\n\n"
                     f"💬 <b>Xabar:</b>\n{message.text or 'Media fayl'}",
                parse_mode="HTML"
            )
            if not message.text:
                await message.forward(chat_id=admin_id)
        except Exception:
            pass
            
    await message.answer(
        "✅ <b>Rahmat! Xabaringiz adminga muvaffaqiyatli yuborildi.</b>\n"
        "Tez orada murojaatingiz ko'rib chiqiladi.",
        parse_mode="HTML",
        reply_markup=get_main_menu()
    )
    await state.clear()

@private_router.message()
async def process_private_message(message: types.Message, state: FSMContext):
    current_state = await state.get_state()
    if current_state:
        return

    # Skanerga kirmasdan link yuborilganda tekshirish
    if message.text in ["🔍 Akkauntni Skanerlash", "📖 Qo'llanma", "ℹ️ Bot Haqida", "👨‍💻 Dasturchi haqida", "🎧 Qo'llab-quvvatlash"]:
        return

    text = message.text or message.caption
    if not text:
        return
        
    is_banned = await check_link(text)
    
    if is_banned:
        await message.reply("🔴 <b>DIQQAT!</b> \n\nBu resurs taqiqlanganlar ro'yxatida bor!", parse_mode="HTML")
    else:
        await message.reply("🟢 <b>Hozircha xavfsiz.</b>", parse_mode="HTML")
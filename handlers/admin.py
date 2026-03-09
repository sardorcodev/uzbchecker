from aiogram import Router, types, F
from aiogram.filters import Command, StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.exceptions import TelegramBadRequest
import asyncio

from sqlalchemy.future import select
from sqlalchemy import func
from db.database import async_session
from db.models import BannedResource
from checker import clean_identifier
from db.models import BotUser
from config import ADMINS

admin_router = Router()

class AdminState(StatesGroup):
    add_ban = State()
    del_ban = State()
    broadcast = State()

def get_admin_keyboard():
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="📊 Statistika", callback_data="admin_stats"),
                InlineKeyboardButton(text="📋 Ro'yxatni ko'rish", callback_data="admin_list")
            ],
            [
                InlineKeyboardButton(text="➕ Kanal Qo'shish", callback_data="admin_add"),
                InlineKeyboardButton(text="➖ Kanal O'chirish", callback_data="admin_del")
            ],
            [
                InlineKeyboardButton(text="🔊 Barchaga xabar yuborish", callback_data="admin_broadcast") # YANgI TUGMA
            ],
            [
                InlineKeyboardButton(text="❌ Menyuni Yopish", callback_data="admin_close")
            ]
        ]
    )

@admin_router.message(Command("admin"))
async def admin_panel_cmd(message: types.Message, state: FSMContext):
    if message.from_user.id not in ADMINS:
        return
    
    await state.clear()
    await message.answer(
        "🛡 **Boshqaruv Markazi (Admin Panel)**\n\n"
        "Kerakli bo'limni tanlang:",
        reply_markup=get_admin_keyboard(),
        parse_mode="Markdown"
    )

@admin_router.callback_query(F.data == "admin_stats")
async def show_stats(call: types.CallbackQuery):
    if call.from_user.id not in ADMINS: return
    
    async with async_session() as session:
        # Kanallar soni
        query_ban = select(func.count()).select_from(BannedResource)
        total_banned = (await session.execute(query_ban)).scalar() or 0
        
        # Foydalanuvchilar soni
        query_users = select(func.count()).select_from(BotUser)
        total_users = (await session.execute(query_users)).scalar() or 0

    text = (
        "📊 **Tizim Statistikasi:**\n\n"
        f"👥 Jami foydalanuvchilar: **{total_users} ta**\n"
        f"🚫 Taqiqlangan resurslar: **{total_banned} ta**\n"
        "🟢 Skaner holati: **Faol**"
    )
    
    try:
        await call.message.edit_text(text, reply_markup=get_admin_keyboard(), parse_mode="Markdown")
    except TelegramBadRequest:
        pass
    
    await call.answer()

@admin_router.callback_query(F.data == "admin_list")
async def list_bans_inline(call: types.CallbackQuery):
    if call.from_user.id not in ADMINS: return
    
    async with async_session() as session:
        query = select(BannedResource)
        result = await session.execute(query)
        banned_list = result.scalars().all()

    if not banned_list:
        await call.message.answer("🟢 Baza hozircha bo'm-bo'sh.")
        await call.answer()
        return

    # 1. Eski menyudagi "Kutmoqda..." signalini o'chiramiz
    await call.answer("Ro'yxat yuklanmoqda, biroz kuting...")
    
    # 2. Ro'yxatni qismlarga bo'lib jo'natamiz
    text = "🚫 <b>Taqiqlangan manbalar ro'yxati:</b>\n\n"
    for idx, item in enumerate(banned_list, 1):
        line = f"{idx}. <code>{item.identifier}</code>\n"
        if len(text) + len(line) > 4000:
            await call.message.answer(text, parse_mode="HTML")
            text = ""
        text += line

    if text:
        await call.message.answer(text, parse_mode="HTML")
        
    # 3. MUKAMMAL UX YECHIMI: Eng pastda yana Admin menyusini chiqaramiz!
    await call.message.answer(
        "🛡 **Boshqaruv Markazi (Admin Panel)**\n\n"
        "Kerakli bo'limni tanlang:",
        reply_markup=get_admin_keyboard(),
        parse_mode="Markdown"
    )

@admin_router.callback_query(F.data == "admin_add")
async def add_ban_start(call: types.CallbackQuery, state: FSMContext):
    if call.from_user.id not in ADMINS: return
    
    text = "➕ **Qo'shmoqchi bo'lgan kanal username, ID yoki nomini yuboring:**\n\n_Bekor qilish uchun /cancel bosing._"
    try:
        await call.message.edit_text(text, parse_mode="Markdown")
    except TelegramBadRequest:
        pass
        
    await state.set_state(AdminState.add_ban)
    await call.answer()

@admin_router.message(StateFilter(AdminState.add_ban))
async def add_ban_process(message: types.Message, state: FSMContext):
    if message.text == "/cancel":
        await message.answer("Beketildi.", reply_markup=get_admin_keyboard())
        await state.clear()
        return

    clean_id = clean_identifier(message.text)
    if not clean_id or len(clean_id) < 2:
        await message.answer("❌ Noto'g'ri format. Qaytadan yuboring:")
        return

    async with async_session() as session:
        query = select(BannedResource).where(BannedResource.identifier == clean_id)
        result = await session.execute(query)
        exists = result.scalar_one_or_none()

        if exists:
            await message.answer(f"⚠️ `{(clean_id)}` bazada allaqachon mavjud!", parse_mode="Markdown", reply_markup=get_admin_keyboard())
        else:
            new_ban = BannedResource(identifier=clean_id)
            session.add(new_ban)
            await session.commit()
            await message.answer(f"✅ `{(clean_id)}` bazaga muvaffaqiyatli qo'shildi!", parse_mode="Markdown", reply_markup=get_admin_keyboard())
    
    await state.clear()

@admin_router.callback_query(F.data == "admin_del")
async def del_ban_start(call: types.CallbackQuery, state: FSMContext):
    if call.from_user.id not in ADMINS: return
    
    text = "➖ **O'chirmoqchi bo'lgan kanal username, ID yoki nomini yuboring:**\n\n_Bekor qilish uchun /cancel bosing._"
    try:
        await call.message.edit_text(text, parse_mode="Markdown")
    except TelegramBadRequest:
        pass
        
    await state.set_state(AdminState.del_ban)
    await call.answer()

@admin_router.message(StateFilter(AdminState.del_ban))
async def del_ban_process(message: types.Message, state: FSMContext):
    if message.text == "/cancel":
        await message.answer("Beketildi.", reply_markup=get_admin_keyboard())
        await state.clear()
        return

    clean_id = clean_identifier(message.text)
    
    async with async_session() as session:
        query = select(BannedResource).where(BannedResource.identifier == clean_id)
        result = await session.execute(query)
        exists = result.scalar_one_or_none()

        if exists:
            await session.delete(exists)
            await session.commit()
            await message.answer(f"🗑 `{(clean_id)}` bazadan o'chirildi!", parse_mode="Markdown", reply_markup=get_admin_keyboard())
        else:
            await message.answer(f"❌ `{(clean_id)}` bazadan topilmadi.", parse_mode="Markdown", reply_markup=get_admin_keyboard())
            
    await state.clear()

@admin_router.callback_query(F.data == "admin_close")
async def close_admin(call: types.CallbackQuery):
    if call.from_user.id not in ADMINS: return
    try:
        await call.message.delete()
    except TelegramBadRequest:
        pass
    await call.answer()

# --- 5. BARCHAGA XABAR YUBORISH ---
@admin_router.callback_query(F.data == "admin_broadcast")
async def broadcast_start(call: types.CallbackQuery, state: FSMContext):
    if call.from_user.id not in ADMINS: return
    
    text = "🔊 **Ommaviy xabar yuborish**\n\nIltimos, barchaga bormoqchi bo'lgan xabarni (matn, rasm yoki video bo'lishi mumkin) yuboring:\n\n_Bekor qilish uchun /cancel bosing._"
    try:
        await call.message.edit_text(text, parse_mode="Markdown")
    except TelegramBadRequest:
        pass
        
    await state.set_state(AdminState.broadcast)
    await call.answer()

@admin_router.message(StateFilter(AdminState.broadcast))
async def broadcast_process(message: types.Message, state: FSMContext):
    if message.text == "/cancel":
        await message.answer("Beketildi.", reply_markup=get_admin_keyboard())
        await state.clear()
        return

    # Bazadan barcha userlarni olamiz
    async with async_session() as session:
        query = select(BotUser.telegram_id)
        result = await session.execute(query)
        user_ids = result.scalars().all()

    if not user_ids:
        await message.answer("❌ Tizimda foydalanuvchilar yo'q.", reply_markup=get_admin_keyboard())
        await state.clear()
        return

    # Jarayon boshlanganini adminga aytib qo'yamiz
    wait_msg = await message.answer(f"⏳ Xabar {len(user_ids)} ta foydalanuvchiga yuborilmoqda. Iltimos kuting...")
    
    success_count = 0
    fail_count = 0
    
    for uid in user_ids:
        try:
            # Xabarni nusxalab hammaga jo'natamiz (Rasm, matn farqi yo'q)
            await message.copy_to(chat_id=uid)
            success_count += 1
            await asyncio.sleep(0.05) # Telegram bloklamasligi uchun kichik tanaffus (Anti-Spam himoyasi)
        except Exception:
            fail_count += 1 # Agar foydalanuvchi botni bloklagan bo'lsa
            
    try:
        await wait_msg.delete()
    except:
        pass

    # Yakuniy hisobot
    report = (
        "✅ **Ommaviy xabar yuborish yakunlandi!**\n\n"
        f"📨 Yuborildi: **{success_count}** ta\n"
        f"❌ Yetib bormadi (Botni bloklaganlar): **{fail_count}** ta"
    )
    await message.answer(report, parse_mode="Markdown", reply_markup=get_admin_keyboard())
    await state.clear()
import asyncio
from pyrogram import Client
from config import API_ID, API_HASH

async def main():
    print("\n" + "="*50)
    print("🔍 CHUQUR TEKSHIRUV (DIAGNOSTIKA) BOSHLANDI")
    print("="*50)
    
    phone = input("📱 Telefon raqamingizni kiriting (+998...): ").strip()

    # Hech qanday murakkab arxitektura yo'q, eng oddiy ulanish
    client = Client(
        name="diagnostika_sessiyasi",
        api_id=API_ID,
        api_hash=API_HASH,
        in_memory=True # Faqat RAM da ishlaydi
    )

    try:
        print("\n⏳ 1. Telegram serveriga ulanilmoqda...")
        await client.connect()
        print("✅ Ulanish muvaffaqiyatli!")

        print("\n⏳ 2. SMS kod so'ralmoqda...")
        sent_code = await client.send_code(phone)
        print("✅ SMS muvaffaqiyatli yuborildi!")

        # Terminalda sizdan kod kutib turadi
        code = input("\n📩 Telegramdan kelgan kodni kiriting: ").strip()

        print("\n⏳ 3. Kod tasdiqlanmoqda (auth.SignIn)...")
        await client.sign_in(
            phone_number=phone,
            phone_code_hash=sent_code.phone_code_hash,
            phone_code=code
        )
        print("🎉 XATOSIZ ISHLADI! Tizimga muvaffaqiyatli kirdik.")
        
        # O'zimizning akkauntni skaner qilib ko'ramiz (ishlayaptimi?)
        print("\n⏳ 4. Kanallar ro'yxati olinmoqda...")
        count = 0
        async for dialog in client.get_dialogs():
            count += 1
        print(f"📊 Jami {count} ta chat topildi!")

    except Exception as e:
        print(f"\n❌ DAHSHATLI XATOLIK: {str(e)}")
        print(f"TURI: {type(e)}")

    finally:
        if client.is_connected:
            await client.disconnect()
            print("\n🧹 Tizimdan tozalanib chiqib ketildi.")

if __name__ == "__main__":
    asyncio.run(main())
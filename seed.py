import asyncio
from sqlalchemy.future import select
from db.database import async_session
from db.models import BannedResource
from checker import clean_identifier

async def seed_database():
    print("⏳ Bazani to'ldirish boshlandi...")
    
    # Shu yerga o'zingiz bilgan taqiqlangan kanallar, guruhlar yoki linklarni yozasiz
    bad_resources = [
        "https://t.me/qimor_uz_123",
        "@scam_crypto_uz",
        "haad_uz",          # Test uchun
        "bad_group_bot",
        "t.me/fake_news_uzb"
    ]

    async with async_session() as session:
        added_count = 0
        skipped_count = 0
        
        for item in bad_resources:
            # 1. Linkni tozalab, faqat toza ID/Username ni ajratib olamiz
            clean_id = clean_identifier(item)
            if not clean_id:
                continue

            # 2. Bazada oldin qo'shilganmi yoki yo'q, tekshiramiz (Dublikat bo'lmasligi uchun)
            query = select(BannedResource).where(BannedResource.identifier == clean_id)
            result = await session.execute(query)
            existing_resource = result.scalar_one_or_none()

            # 3. Agar yo'q bo'lsa, bazaga qo'shamiz
            if not existing_resource:
                new_banned = BannedResource(identifier=clean_id)
                session.add(new_banned)
                added_count += 1
                print(f"➕ Qo'shildi: {clean_id}")
            else:
                skipped_count += 1
                
        # O'zgarishlarni saqlaymiz
        await session.commit()
        
    print("\n" + "="*40)
    print(f"✅ BAZA YANGILANDI!")
    print(f"📈 Yangi qo'shildi: {added_count} ta")
    print(f"⏭ Dublikat sabab o'tkazib yuborildi: {skipped_count} ta")
    print("="*40)

if __name__ == "__main__":
    asyncio.run(seed_database())
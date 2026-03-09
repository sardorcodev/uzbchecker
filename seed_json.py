import asyncio
import json
from sqlalchemy.future import select
from db.database import async_session
from db.models import BannedResource
from checker import clean_identifier

async def seed_database():
    print("⏳ JSON fayldan bazani to'ldirish boshlandi...")

    try:
        # Faylni o'qiymiz
        with open("banned_channels.json", "r", encoding="utf-8") as f:
            bad_resources = json.load(f)
    except FileNotFoundError:
        print("❌ XATOLIK: 'banned_channels.json' fayli loyiha papkasida topilmadi!")
        return
    except json.JSONDecodeError:
        print("❌ XATOLIK: JSON fayl formati noto'g'ri. Verkullar yoki qo'shtirnoqlarni tekshiring.")
        return

    async with async_session() as session:
        added_count = 0
        skipped_count = 0

        for item in bad_resources:
            # Skanerdagi "clean_identifier" yordamida har bir elementni tozalaymiz
            clean_id = clean_identifier(item)
            if not clean_id or len(clean_id) < 2:
                continue

            # Bazada aynan shu manba bormi tekshiramiz
            query = select(BannedResource).where(BannedResource.identifier == clean_id)
            result = await session.execute(query)
            existing_resource = result.scalar_one_or_none()

            # Yo'q bo'lsa, xavfsiz holatda qo'shamiz
            if not existing_resource:
                new_banned = BannedResource(identifier=clean_id)
                session.add(new_banned)
                added_count += 1
            else:
                skipped_count += 1

        # Tranzaksiyani saqlash
        await session.commit()

    print("\n" + "="*40)
    print(f"✅ BAZA MUVAFFAQIYATLI TO'LDIRILDI!")
    print(f"📈 Yangi qo'shildi: {added_count} ta")
    print(f"⏭ O'tkazib yuborildi (dublikat/oldin bor): {skipped_count} ta")
    print("="*40)

if __name__ == "__main__":
    asyncio.run(seed_database())
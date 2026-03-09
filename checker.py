from sqlalchemy.future import select
from db.database import async_session
from db.models import BannedResource

def clean_identifier(text: str) -> str:
    text = text.lower()
    prefixes = ["https://", "http://", "www.", "t.me/", "@"]
    for prefix in prefixes:
        text = text.replace(prefix, "")
    return text.strip()

async def check_link(text: str) -> bool:
    """
    Foydalanuvchi yuborgan xabarni bazadan asinxron tarzda tekshiradi.
    """
    words = text.split()
    clean_words = [clean_identifier(word) for word in words]
    
    if not clean_words:
        return False

    async with async_session() as session:
        # Kiritilgan so'zlar ro'yxatimiz bazada bormi-yo'qmi, bir urunishda tekshiramiz
        query = select(BannedResource).where(BannedResource.identifier.in_(clean_words))
        result = await session.execute(query)
        
        # Agar bitta bo'lsa ham topilsa, demak taqiqlangan
        found = result.scalars().first()
        return bool(found)
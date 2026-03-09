from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware
from services.scanner import AccountScanner

# API ilovasini yaratamiz
app = FastAPI(
    title="Uz Safe Shield API", 
    description="Taqiqlangan resurslarni skanerlash API tizimi"
)

# Frontend qism (React/Vue/HTML) muammosiz ulanishi uchun CORS sozlamalari
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # Keyinchalik loyihani serverga qo'yganda faqat o'zingizning domeningizni yozasiz
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Login jarayoni ko'p bosqichli bo'lgani uchun, foydalanuvchi obyektini xotirada saqlab turamiz
active_scans = {}

# Frontend'dan keladigan ma'lumotlar qolipi (Pydantic modellari)
class PhoneRequest(BaseModel):
    phone_number: str

class CodeRequest(BaseModel):
    phone_number: str
    code: str

class PasswordRequest(BaseModel):
    phone_number: str
    password: str

@app.post("/api/scan/send-code")
async def send_code_api(req: PhoneRequest):
    """1-bosqich: Telefon raqamni qabul qilib, Telegramdan kod so'rash"""
    scanner = AccountScanner(req.phone_number)
    try:
        # Kodni so'raymiz
        await scanner.connect_and_send_code()
        
        # Skaner obyektini xotirada saqlab turamiz (keyingi qadam uchun)
        active_scans[req.phone_number] = scanner
        
        return {"status": "success", "message": "SMS kod yuborildi"}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/api/scan/verify-and-scan")
async def verify_and_scan_api(req: CodeRequest):
    """2-bosqich: Kodni kiritish va skanerlashni boshlash (yoki parol so'rash)"""
    scanner = active_scans.get(req.phone_number)
    
    if not scanner:
        raise HTTPException(status_code=400, detail="Sessiya topilmadi yoki eskirgan. Iltimos, raqamni qayta kiriting.")

    # Kodni kiritamiz
    result = await scanner.sign_in_and_scan(req.code)
    
    # Agar 2FA parol kerak bo'lsa, foydalanuvchini xotiradan O'CHIRMAYMIZ, jarayon davom etadi
    if isinstance(result, dict) and result.get("status") == "password_needed":
        return result
        
    # Agar xato yuz bersa yoki skanerlash muvaffaqiyatli tugasa, xavfsizlik uchun xotiradan tozalaymiz
    if req.phone_number in active_scans:
        del active_scans[req.phone_number]
        
    return result

@app.post("/api/scan/verify-password")
async def verify_password_api(req: PasswordRequest):
    """3-bosqich: Agar akkauntda 2FA bo'lsa, parolni tasdiqlash va skanerlash"""
    scanner = active_scans.get(req.phone_number)
    
    if not scanner:
        raise HTTPException(status_code=400, detail="Sessiya topilmadi yoki eskirgan. Iltimos, boshidan boshlang.")

    try:
        # Parolni tekshirib, skanerlashni davom ettiramiz
        result = await scanner.check_password_and_scan(req.password)
        return result
    finally:
        # Oxirgi bosqich bo'lgani uchun, har qanday holatda ham sessiyani xotiradan tozalaymiz
        if req.phone_number in active_scans:
            del active_scans[req.phone_number]
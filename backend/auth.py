"""
auth.py
Foydalanuvchi parolini hashlash, tekshirish va JWT token yaratish uchun modul
"""

from datetime import datetime, timedelta
from typing import Optional
import jwt
from passlib.context import CryptContext
from config import settings


# Parollarni hashlash uchun kontekst (bcrypt ishlatiladi)
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


# -------------------------------
# 🔑 PAROL FUNKSIYALARI
# -------------------------------
def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Kiritilgan parolni tekshirish"""
    return pwd_context.verify(plain_password, hashed_password)


def get_password_hash(password: str) -> str:
    """Parolni hashlash (72 belgidan uzun bo'lmasligi kerak)"""
    if len(password.encode("utf-8")) > 72:
        raise ValueError("Parol 72 belgidan uzun bo'lmasligi kerak!")
    return pwd_context.hash(password)


# -------------------------------
# 🧾 JWT TOKEN FUNKSIYALARI
# -------------------------------
def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    """
    JWT token yaratish
    :param data: foydalanuvchi ma'lumotlari (payload)
    :param expires_delta: amal qilish muddati (ixtiyoriy)
    """
    to_encode = data.copy()

    expire = datetime.utcnow() + (
        expires_delta or timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    )
    to_encode.update({"exp": expire})

    encoded_jwt = jwt.encode(
        to_encode,
        settings.SECRET_KEY,
        algorithm=settings.ALGORITHM,
    )
    return encoded_jwt


def decode_token(token: str) -> Optional[dict]:
    """
    JWT tokenni decode qilish (tekshirish)
    :param token: JWT string
    :return: payload (agar token haqiqiy bo'lsa)
    """
    try:
        payload = jwt.decode(
            token,
            settings.SECRET_KEY,
            algorithms=[settings.ALGORITHM],
        )
        return payload
    except jwt.ExpiredSignatureError:
        # Token muddati tugagan
        return None
    except jwt.InvalidTokenError:
        # Token yaroqsiz yoki noto‘g‘ri
        return None

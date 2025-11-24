from datetime import datetime
import httpx
from config import settings


def format_price(price: float) -> str:
    """Narxni formatlash: 86000 → "86 000 so'm" """
    return f"{price:,.0f}".replace(",", " ") + " so'm"


def format_datetime(dt: str) -> str:
    """Vaqtni formatlash"""
    try:
        dt_obj = datetime.fromisoformat(dt.replace('Z', '+00:00'))
        return dt_obj.strftime("%d.%m.%Y %H:%M")
    except:
        return dt


def format_time_only(dt: str) -> str:
    """Faqat vaqtni formatlash: 14:33"""
    try:
        dt_obj = datetime.fromisoformat(dt.replace('Z', '+00:00'))
        return dt_obj.strftime("%H:%M")
    except:
        return dt


async def get_all_users():
    """Barcha foydalanuvchilarning telegram_id'larini olish"""
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{settings.API_URL}/api/users/all",
                timeout=30.0
            )
            if response.status_code == 200:
                users = response.json()
                return [user['telegram_id'] for user in users]
            return []
    except Exception as e:
        print(f"Error getting users: {e}")
        return []


async def api_get(endpoint: str):
    """Backend'dan ma'lumot olish"""
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{settings.API_URL}{endpoint}",
                timeout=15.0
            )
            if response.status_code == 200:
                return response.json()
            return None
    except Exception as e:
        print(f"API GET error: {e}")
        return None


async def api_post(endpoint: str, data: dict):
    """Backend'ga POST so'rov"""
    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{settings.API_URL}{endpoint}",
                json=data,
                timeout=15.0
            )
            if response.status_code in [200, 201]:
                return response.json()
            return None
    except Exception as e:
        print(f"API POST error: {e}")
        return None


async def api_put(endpoint: str, data: dict):
    """Backend'ga PUT so'rov"""
    try:
        async with httpx.AsyncClient() as client:
            response = await client.put(
                f"{settings.API_URL}{endpoint}",
                json=data,
                timeout=15.0
            )
            if response.status_code == 200:
                return response.json()
            return None
    except Exception as e:
        print(f"API PUT error: {e}")
        return None


async def api_delete(endpoint: str):
    """Backend'dan DELETE so'rov"""
    try:
        async with httpx.AsyncClient() as client:
            response = await client.delete(
                f"{settings.API_URL}{endpoint}",
                timeout=15.0
            )
            return response.status_code in [200, 204]
    except Exception as e:
        print(f"API DELETE error: {e}")
        return False


def paginate(items: list, page: int = 1, per_page: int = 10):
    """Ro'yxatni pagination qilish"""
    start = (page - 1) * per_page
    end = start + per_page
    return items[start:end]


def truncate_text(text: str, max_length: int = 50) -> str:
    """Matnni qisqartirish"""
    if len(text) <= max_length:
        return text
    return text[:max_length] + "..."
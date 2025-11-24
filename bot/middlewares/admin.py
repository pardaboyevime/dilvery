from typing import Callable, Dict, Any, Awaitable
from aiogram import BaseMiddleware
from aiogram.types import Message, CallbackQuery
from config import settings


def is_admin(user_id: int) -> bool:
    """Foydalanuvchi admin ekanligini tekshirish"""
    return user_id in settings.ADMIN_IDS


class AdminMiddleware(BaseMiddleware):
    """Admin huquqlarini tekshirish middleware"""
    
    async def __call__(
        self,
        handler: Callable[[Message, Dict[str, Any]], Awaitable[Any]],
        event: Message | CallbackQuery,
        data: Dict[str, Any]
    ) -> Any:
        user_id = event.from_user.id
        
        # Admin emasligini tekshirish
        if not is_admin(user_id):
            if isinstance(event, Message):
                await event.answer("❌ Bu buyruq faqat adminlar uchun!")
            elif isinstance(event, CallbackQuery):
                await event.answer("❌ Sizda ruxsat yo'q!", show_alert=True)
            return
        
        # Admin bo'lsa - davom ettirish
        return await handler(event, data)
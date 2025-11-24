from aiogram import Router, F
from aiogram.types import Message
from middlewares.admin import AdminMiddleware
from utils.admin_helpers import api_get, format_price

router = Router()
router.message.middleware(AdminMiddleware())


@router.message(F.text == "📈 Statistika")
async def show_statistics(message: Message):
    """Statistika ko'rsatish"""
    stats = await api_get("/api/admin/dashboard")
    
    if not stats:
        await message.answer("❌ Statistikani olishda xatolik")
        return
    
    text = "📈 <b>Statistika</b>\n\n"
    text += f"📅 <b>Bugun:</b> {stats['today_orders']} ta buyurtma\n"
    text += f"💰 <b>Jami summa:</b> {format_price(stats['today_revenue'])}\n"
    text += f"🔥 <b>Aktiv buyurtmalar:</b> {stats['active_orders']} ta\n"
    text += f"👥 <b>Jami foydalanuvchilar:</b> {stats['total_users']} ta\n"
    
    if stats.get('top_product'):
        text += f"\n🏆 <b>Eng ko'p sotilgan:</b> {stats['top_product']}"
    
    await message.answer(text, parse_mode="HTML")
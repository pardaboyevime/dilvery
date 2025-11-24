from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from middlewares.admin import AdminMiddleware
from keyboards.admin import get_orders_filter_keyboard
from utils.admin_helpers import api_get, format_price, format_time_only
from config import settings

router = Router()
router.message.middleware(AdminMiddleware())
router.callback_query.middleware(AdminMiddleware())


@router.message(F.text == "🧾 Buyurtmalar")
async def show_orders_menu(message: Message):
    """Buyurtmalar menyusi"""
    await message.answer(
        "🧾 <b>Buyurtmalar</b>\n\n"
        "Qaysi buyurtmalarni ko'rmoqchisiz?",
        reply_markup=get_orders_filter_keyboard(),
        parse_mode="HTML"
    )


@router.callback_query(F.data.startswith("orders_"))
async def show_orders(callback: CallbackQuery):
    """Buyurtmalarni ko'rsatish"""
    filter_type = callback.data.split("_")[1]
    
    # Backend'dan buyurtmalar
    endpoint = "/api/orders"
    if filter_type != "all":
        endpoint += f"?status={filter_type}"
    
    orders = await api_get(endpoint)
    
    if not orders:
        await callback.message.edit_text(
            "📭 Buyurtmalar yo'q",
            reply_markup=get_orders_filter_keyboard()
        )
        return
    
    # Buyurtmalarni formatlash
    text = f"🧾 <b>Buyurtmalar ({len(orders)} ta)</b>\n\n"
    
    for order in orders[:10]:  # Faqat birinchi 10 ta
        status_emoji = {
            "pending": "⏳",
            "confirmed": "✅",
            "cooking": "👨‍🍳",
            "delivering": "🚗",
            "done": "✅",
            "cancelled": "❌"
        }
        
        emoji = status_emoji.get(order['status'], "📦")
        
        # Items
        items_text = ", ".join([
            f"{item['name_snapshot']} ({item['quantity']}x)" 
            for item in order['items'][:2]  # Birinchi 2 ta
        ])
        
        if len(order['items']) > 2:
            items_text += f" +{len(order['items']) - 2} ta"
        
        text += f"{emoji} <b>#{order['id']}</b> | {format_price(order['final_total'])}\n"
        text += f"   {items_text}\n"
        text += f"   🕒 {format_time_only(order['created_at'])}\n\n"
    
    if len(orders) > 10:
        text += f"... va yana {len(orders) - 10} ta buyurtma"
    
    await callback.message.edit_text(
        text,
        reply_markup=get_orders_filter_keyboard(),
        parse_mode="HTML"
    )
    await callback.answer()


async def notify_admins_new_order(bot, order: dict):
    """Yangi buyurtma haqida adminlarga xabar yuborish"""
    text = f"🆕 <b>Yangi buyurtma!</b>\n\n"
    text += f"📝 Buyurtma #{order['id']}\n"
    text += f"💰 Summa: {format_price(order['final_total'])}\n\n"
    
    # Items
    for item in order['items'][:3]:
        text += f"• {item['name_snapshot']} x{item['quantity']}\n"
    
    if len(order['items']) > 3:
        text += f"• +{len(order['items']) - 3} ta mahsulot\n"
    
    text += f"\n📍 {order.get('address', 'N/A')}\n"
    text += f"📞 {order['phone']}"
    
    # Barcha adminlarga yuborish
    for admin_id in settings.ADMIN_IDS:
        try:
            await bot.send_message(
                chat_id=admin_id,
                text=text,
                parse_mode="HTML"
            )
        except Exception as e:
            print(f"Failed to send to admin {admin_id}: {e}")
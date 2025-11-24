import asyncio
import logging
import json
from aiogram import Bot, Dispatcher, F, Router
from aiogram.filters import CommandStart, Command
from aiogram.types import Message, WebAppInfo, KeyboardButton, ReplyKeyboardMarkup, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.types.web_app_data import WebAppData
import httpx
from config import settings
from locales import get_text

# Logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Bot va Dispatcher
bot = Bot(token=settings.BOT_TOKEN)
dp = Dispatcher()
router = Router()


# ============= KEYBOARDS =============

def get_main_keyboard(lang="uz"):
    """Asosiy menu"""
    keyboard = ReplyKeyboardMarkup(
        keyboard=[
            [
                KeyboardButton(
                    text=get_text("open_menu", lang),
                    web_app=WebAppInfo(url=settings.WEBAPP_URL)
                )
            ],
            [
                KeyboardButton(text=get_text("my_orders", lang)),
                KeyboardButton(text=get_text("branches", lang))
            ],
            [
                KeyboardButton(text=get_text("settings", lang)),
                KeyboardButton(text=get_text("contact", lang))
            ]
        ],
        resize_keyboard=True
    )
    return keyboard


def get_language_keyboard():
    """Til tanlash"""
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="🇺🇿 O'zbekcha", callback_data="lang_uz"),
                InlineKeyboardButton(text="🇷🇺 Русский", callback_data="lang_ru")
            ]
        ]
    )
    return keyboard


# ============= HELPER FUNCTIONS =============

async def get_user_lang(user_id: int) -> str:
    """Foydalanuvchi tilini olish"""
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{settings.API_URL}/api/users/{user_id}",
                timeout=10.0
            )
            if response.status_code == 200:
                user_data = response.json()
                return user_data.get("lang", "uz")
    except:
        pass
    return "uz"


# ============= HANDLERS =============

@router.message(CommandStart())
async def cmd_start(message: Message):
    """Start buyrug'i"""
    user_id = message.from_user.id
    name = message.from_user.full_name
    
    # Foydalanuvchini backend'ga yuborish
    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{settings.API_URL}/api/users",
                json={
                    "telegram_id": user_id,
                    "name": name,
                    "lang": "uz"
                },
                timeout=10.0
            )
            
            if response.status_code == 200:
                user_data = response.json()
                lang = user_data.get("lang", "uz")
                
                welcome_text = get_text("welcome", lang, name=name)
                await message.answer(
                    welcome_text,
                    reply_markup=get_main_keyboard(lang),
                    parse_mode="HTML"
                )
            else:
                logger.error(f"Failed to create user: {response.status_code}")
                await message.answer(
                    get_text("welcome", "uz", name=name),
                    reply_markup=get_main_keyboard("uz"),
                    parse_mode="HTML"
                )
    
    except Exception as e:
        logger.error(f"Error in start handler: {e}")
        await message.answer(
            get_text("welcome", "uz", name=name),
            reply_markup=get_main_keyboard("uz"),
            parse_mode="HTML"
        )


@router.message(F.text.in_(["⚙️ Sozlamalar", "⚙️ Настройки"]))
async def settings_handler(message: Message):
    """Sozlamalar"""
    user_id = message.from_user.id
    lang = await get_user_lang(user_id)
    
    await message.answer(
        get_text("choose_language", lang),
        reply_markup=get_language_keyboard()
    )


@router.callback_query(F.data.startswith("lang_"))
async def language_callback(callback_query):
    """Til o'zgartirish"""
    lang = callback_query.data.split("_")[1]
    user_id = callback_query.from_user.id
    
    try:
        async with httpx.AsyncClient() as client:
            await client.patch(
                f"{settings.API_URL}/api/users/{user_id}",
                json={"lang": lang},
                timeout=10.0
            )
        
        await callback_query.message.edit_text(
            get_text("language_changed", lang),
            reply_markup=None
        )
        
        # Yangi tilda asosiy menyu
        await callback_query.message.answer(
            get_text("main_menu", lang),
            reply_markup=get_main_keyboard(lang)
        )
    
    except Exception as e:
        logger.error(f"Error changing language: {e}")
        await callback_query.answer("Xatolik yuz berdi / Произошла ошибка")


@router.message(F.text.in_(["📦 Buyurtmalarim", "📦 Мои заказы"]))
async def my_orders_handler(message: Message):
    """Mening buyurtmalarim"""
    user_id = message.from_user.id
    lang = await get_user_lang(user_id)
    
    try:
        async with httpx.AsyncClient() as client:
            # Buyurtmalarni olish
            orders_response = await client.get(
                f"{settings.API_URL}/api/orders/my/{user_id}",
                timeout=10.0
            )
            
            if orders_response.status_code != 200:
                await message.answer(get_text("no_orders", lang), parse_mode="HTML")
                return
            
            orders = orders_response.json()
            
            if not orders:
                await message.answer(get_text("no_orders", lang), parse_mode="HTML")
                return
            
            # Buyurtmalarni ko'rsatish
            for order in orders[:5]:  # Oxirgi 5 ta
                status_emoji = {
                    "pending": "⏳",
                    "confirmed": "✅",
                    "cooking": "👨‍🍳",
                    "delivering": "🚗",
                    "done": "✅",
                    "cancelled": "❌"
                }
                
                status_text_uz = {
                    "pending": "Kutilmoqda",
                    "confirmed": "Tasdiqlandi",
                    "cooking": "Tayyorlanmoqda",
                    "delivering": "Yo'lda",
                    "done": "Yetkazildi",
                    "cancelled": "Bekor qilindi"
                }
                
                status_text_ru = {
                    "pending": "Ожидание",
                    "confirmed": "Подтвержден",
                    "cooking": "Готовится",
                    "delivering": "В пути",
                    "done": "Доставлен",
                    "cancelled": "Отменен"
                }
                
                status_texts = status_text_uz if lang == "uz" else status_text_ru
                
                text = f"{status_emoji.get(order['status'], '📦')} <b>Buyurtma #{order['id']}</b>\n"
                text += f"💰 Summa: {order['final_total']:,.0f} so'm\n"
                text += f"📅 Sana: {order['created_at'][:10]}\n"
                text += f"📊 Holat: {status_texts.get(order['status'], order['status'])}\n"
                
                if order['items']:
                    text += f"\n📝 Mahsulotlar:\n"
                    for item in order['items'][:3]:  # Birinchi 3 ta
                        text += f"  • {item['name_snapshot']} x{item['quantity']}\n"
                
                await message.answer(text, parse_mode="HTML")
            
            if len(orders) > 5:
                await message.answer(f"... va yana {len(orders) - 5} ta buyurtma")
    
    except Exception as e:
        logger.error(f"Error getting orders: {e}")
        await message.answer(get_text("error", lang), parse_mode="HTML")


@router.message(F.text.in_(["🏢 Filiallar", "🏢 Филиалы"]))
async def branches_handler(message: Message):
    """Filiallar ro'yxati"""
    user_id = message.from_user.id
    lang = await get_user_lang(user_id)
    
    try:
        async with httpx.AsyncClient() as client:
            # Filiallarni olish
            branches_response = await client.get(
                f"{settings.API_URL}/api/branches",
                timeout=10.0
            )
            
            if branches_response.status_code != 200:
                await message.answer(get_text("error", lang), parse_mode="HTML")
                return
            
            branches = branches_response.json()
            
            if not branches:
                await message.answer(get_text("no_branches", lang), parse_mode="HTML")
                return
            
            branches_text_uz = "🏢 <b>Bizning filiallar:</b>\n\n"
            branches_text_ru = "🏢 <b>Наши филиалы:</b>\n\n"
            
            text = branches_text_uz if lang == "uz" else branches_text_ru
            
            for branch in branches:
                name = branch['name_uz'] if lang == "uz" else branch['name_ru']
                address = branch['address_uz'] if lang == "uz" else branch['address_ru']
                
                text += f"📍 <b>{name}</b>\n"
                text += f"   {address}\n"
                text += f"   📞 {branch.get('phone', 'N/A')}\n"
                text += f"   ⏰ {branch['work_hours']}\n\n"
            
            await message.answer(text, parse_mode="HTML")
    
    except Exception as e:
        logger.error(f"Error getting branches: {e}")
        await message.answer(get_text("error", lang), parse_mode="HTML")


@router.message(F.text.in_(["📞 Aloqa", "📞 Контакты"]))
async def contact_handler(message: Message):
    """Aloqa ma'lumotlari"""
    user_id = message.from_user.id
    lang = await get_user_lang(user_id)
    
    text = get_text("contact_info", lang)
    await message.answer(text, parse_mode="HTML")


@router.message(F.web_app_data)
async def handle_webapp_data(message: Message):
    """WebApp'dan kelgan ma'lumotlarni qabul qilish"""
    try:
        data = json.loads(message.web_app_data.data)
        logger.info(f"Received WebApp data: {data}")
        
        # Buyurtmani backend'ga yuborish
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{settings.API_URL}/api/orders",
                json=data,
                timeout=15.0
            )
            
            if response.status_code == 200:
                order = response.json()
                user_id = message.from_user.id
                lang = await get_user_lang(user_id)
                
                # Muvaffaqiyatli xabar
                text = get_text("order_confirmed", lang, 
                              order_id=order['id'], 
                              total=f"{order['final_total']:,.0f}")
                
                await message.answer(text, parse_mode="HTML")
            else:
                logger.error(f"Failed to create order: {response.status_code} - {response.text}")
                await message.answer("❌ Xatolik yuz berdi. Iltimos, qaytadan urinib ko'ring.")
    
    except json.JSONDecodeError as e:
        logger.error(f"JSON decode error: {e}")
        await message.answer("❌ Ma'lumotlarni o'qishda xatolik")
    except Exception as e:
        logger.error(f"Error handling webapp data: {e}")
        await message.answer("❌ Xatolik yuz berdi")


# ============= MAIN =============

async def main():
    """Bot ishga tushirish"""
    # Admin handler'larni import qilish
    try:
        from handlers.admin import menu, orders, products, stats, broadcast, banners, branches
        
        # Router'larni qo'shish
        dp.include_router(menu.router)
        dp.include_router(orders.router)
        dp.include_router(products.router)
        dp.include_router(stats.router)
        dp.include_router(broadcast.router)
        dp.include_router(banners.router)
        dp.include_router(branches.router)
        
        logger.info("Admin handlers loaded successfully")
    except ImportError as e:
        logger.warning(f"Admin handlers not found: {e}")
    
    # Main router
    dp.include_router(router)
    
    logger.info("Bot started!")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
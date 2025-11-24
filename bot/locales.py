"""
Til tizimi - O'zbekcha va Ruscha tarjimalar
"""

TRANSLATIONS = {
    "uz": {
        # Asosiy
        "welcome": "👋 Assalomu alaykum, {name}!\n\n🍔 EVOS Delivery botiga xush kelibsiz!\n\n📱 Menyuni ochish uchun quyidagi tugmani bosing.",
        "main_menu": "🏠 Asosiy menyu",
        
        # Tugmalar
        "open_menu": "🍽 Menyuni ochish",
        "my_orders": "📦 Buyurtmalarim",
        "branches": "🏢 Filiallar",
        "settings": "⚙️ Sozlamalar",
        "contact": "📞 Aloqa",
        
        # Sozlamalar
        "choose_language": "Tilni tanlang:",
        "language_changed": "✅ Til o'zbekchaga o'zgartirildi!",
        
        # Buyurtmalar
        "no_orders": "📭 Sizda hali buyurtmalar yo'q.\n\n🍔 Birinchi buyurtmani bering!",
        "order_confirmed": "✅ <b>Buyurtma qabul qilindi!</b>\n\n📝 Buyurtma raqami: <b>#{order_id}</b>\n💰 Summa: <b>{total} so'm</b>\n\n📞 Tez orada operatorimiz aloqaga chiqadi!",
        "order_status_pending": "⏳ Kutilmoqda",
        "order_status_confirmed": "✅ Tasdiqlandi",
        "order_status_cooking": "👨‍🍳 Tayyorlanmoqda",
        "order_status_delivering": "🚗 Yo'lda",
        "order_status_done": "✅ Yetkazildi",
        "order_status_cancelled": "❌ Bekor qilindi",
        
        # Filiallar
        "no_branches": "Filiallar topilmadi.",
        "branches_list": "🏢 <b>Bizning filiallar:</b>\n\n",
        
        # Savat
        "cart_empty": "🛒 Savatingiz bo'sh",
        "total": "Jami",
        "order_now": "Buyurtma berish",
        
        # Aloqa
        "contact_info": "📞 <b>Aloqa ma'lumotlari:</b>\n\n📱 Telefon: +998 71 200 00 00\n📧 Email: info@evos.uz\n🌐 Web: evos.uz\n\n⏰ Ish vaqti: 09:00 - 23:00",
        
        # Xatolar
        "error": "❌ Xatolik yuz berdi. Qaytadan urinib ko'ring.",
        "not_found": "❌ Topilmadi",
        "try_again": "Qaytadan urinib ko'ring"
    },
    
    "ru": {
        # Asosiy
        "welcome": "👋 Здравствуйте, {name}!\n\n🍔 Добро пожаловать в EVOS Delivery!\n\n📱 Нажмите кнопку ниже, чтобы открыть меню.",
        "main_menu": "🏠 Главное меню",
        
        # Tugmalar
        "open_menu": "🍽 Открыть меню",
        "my_orders": "📦 Мои заказы",
        "branches": "🏢 Филиалы",
        "settings": "⚙️ Настройки",
        "contact": "📞 Контакты",
        
        # Sozlamalar
        "choose_language": "Выберите язык:",
        "language_changed": "✅ Язык изменен на русский!",
        
        # Buyurtmalar
        "no_orders": "📭 У вас пока нет заказов.\n\n🍔 Сделайте первый заказ!",
        "order_confirmed": "✅ <b>Заказ принят!</b>\n\n📝 Номер заказа: <b>#{order_id}</b>\n💰 Сумма: <b>{total} сум</b>\n\n📞 В ближайшее время оператор свяжется с вами!",
        "order_status_pending": "⏳ Ожидание",
        "order_status_confirmed": "✅ Подтвержден",
        "order_status_cooking": "👨‍🍳 Готовится",
        "order_status_delivering": "🚗 В пути",
        "order_status_done": "✅ Доставлен",
        "order_status_cancelled": "❌ Отменен",
        
        # Filiallar
        "no_branches": "Филиалы не найдены.",
        "branches_list": "🏢 <b>Наши филиалы:</b>\n\n",
        
        # Savat
        "cart_empty": "🛒 Ваша корзина пуста",
        "total": "Итого",
        "order_now": "Оформить заказ",
        
        # Aloqa
        "contact_info": "📞 <b>Контактная информация:</b>\n\n📱 Телефон: +998 71 200 00 00\n📧 Email: info@evos.uz\n🌐 Web: evos.uz\n\n⏰ Время работы: 09:00 - 23:00",
        
        # Xatolar
        "error": "❌ Произошла ошибка. Попробуйте снова.",
        "not_found": "❌ Не найдено",
        "try_again": "Попробуйте снова"
    }
}


def get_text(key: str, lang: str = "uz", **kwargs) -> str:
    """
    Tilga qarab matn qaytarish
    
    Args:
        key: Kalit so'z
        lang: Til kodi (uz, ru)
        **kwargs: Format parametrlari
    
    Returns:
        Tarjima qilingan matn
    
    Example:
        get_text("welcome", "uz", name="Ali")
        get_text("order_confirmed", "ru", order_id=123, total="50,000")
    """
    # Tilni tekshirish
    if lang not in TRANSLATIONS:
        lang = "uz"
    
    # Matnni olish
    text = TRANSLATIONS[lang].get(key, key)
    
    # Parametrlarni formatlash
    if kwargs:
        try:
            text = text.format(**kwargs)
        except KeyError as e:
            print(f"Warning: Missing parameter {e} for key '{key}'")
        except Exception as e:
            print(f"Warning: Format error for key '{key}': {e}")
    
    return text


def get_all_keys():
    """Barcha mavjud kalitlarni qaytarish (debug uchun)"""
    return list(TRANSLATIONS["uz"].keys())


def add_translation(key: str, uz_text: str, ru_text: str):
    """
    Yangi tarjima qo'shish (runtime'da)
    
    Args:
        key: Kalit so'z
        uz_text: O'zbekcha matn
        ru_text: Ruscha matn
    """
    TRANSLATIONS["uz"][key] = uz_text
    TRANSLATIONS["ru"][key] = ru_text


# Qo'shimcha helper funksiyalar

def format_price(price: float, lang: str = "uz") -> str:
    """Narxni formatlash"""
    formatted = f"{price:,.0f}".replace(",", " ")
    
    if lang == "ru":
        return f"{formatted} сум"
    return f"{formatted} so'm"


def format_date(date_str: str, lang: str = "uz") -> str:
    """Sanani formatlash"""
    try:
        from datetime import datetime
        dt = datetime.fromisoformat(date_str.replace('Z', '+00:00'))
        
        if lang == "ru":
            return dt.strftime("%d.%m.%Y %H:%M")
        return dt.strftime("%d.%m.%Y %H:%M")
    except:
        return date_str


def get_order_status_text(status: str, lang: str = "uz") -> str:
    """Buyurtma holatini olish"""
    status_key = f"order_status_{status}"
    return get_text(status_key, lang)


# Export
__all__ = [
    'get_text',
    'get_all_keys',
    'add_translation',
    'format_price',
    'format_date',
    'get_order_status_text',
    'TRANSLATIONS'
]
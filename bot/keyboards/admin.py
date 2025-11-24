from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton


def get_admin_menu_keyboard():
    """Admin asosiy menyu"""
    keyboard = ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="🧾 Buyurtmalar")],
            [KeyboardButton(text="🍔 Mahsulotlar")],
            [KeyboardButton(text="🏢 Filiallar")],
            [KeyboardButton(text="📈 Statistika")],
            [KeyboardButton(text="📢 Xabar yuborish")],
            [KeyboardButton(text="🖼 Promobanner")],
            [KeyboardButton(text="🔙 Orqaga")]
        ],
        resize_keyboard=True
    )
    return keyboard


def get_products_list_keyboard(products):
    """Mahsulotlar ro'yxati inline keyboard"""
    keyboard = []
    
    for product in products:
        keyboard.append([
            InlineKeyboardButton(
                text=f"{product['name_uz']} - {product['price']:,.0f} so'm",
                callback_data=f"product_{product['id']}"
            )
        ])
    
    keyboard.append([
        InlineKeyboardButton(text="➕ Yangi mahsulot", callback_data="add_product")
    ])
    
    return InlineKeyboardMarkup(inline_keyboard=keyboard)


def get_product_actions_keyboard(product_id):
    """Mahsulot harakatlari"""
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="✏️ Tahrirlash", callback_data=f"edit_product_{product_id}"),
                InlineKeyboardButton(text="❌ O'chirish", callback_data=f"delete_product_{product_id}")
            ],
            [
                InlineKeyboardButton(text="🔙 Orqaga", callback_data="back_to_products")
            ]
        ]
    )
    return keyboard


def get_edit_product_keyboard(product_id):
    """Mahsulot tahrirlash menyusi"""
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="📝 Nomi", callback_data=f"edit_name_{product_id}")],
            [InlineKeyboardButton(text="💰 Narxi", callback_data=f"edit_price_{product_id}")],
            [InlineKeyboardButton(text="📄 Tavsifi", callback_data=f"edit_desc_{product_id}")],
            [InlineKeyboardButton(text="🖼 Rasm URL", callback_data=f"edit_image_{product_id}")],
            [InlineKeyboardButton(text="🔙 Orqaga", callback_data=f"product_{product_id}")]
        ]
    )
    return keyboard


def get_confirm_delete_keyboard(product_id):
    """O'chirishni tasdiqlash"""
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="✅ Ha, o'chirish", callback_data=f"confirm_delete_{product_id}"),
                InlineKeyboardButton(text="❌ Yo'q", callback_data=f"product_{product_id}")
            ]
        ]
    )
    return keyboard


def get_banners_list_keyboard(banners):
    """Bannerlar ro'yxati"""
    keyboard = []
    
    for banner in banners:
        keyboard.append([
            InlineKeyboardButton(
                text=f"🖼 {banner['title']}",
                callback_data=f"banner_{banner['id']}"
            )
        ])
    
    keyboard.append([
        InlineKeyboardButton(text="➕ Yangi banner", callback_data="add_banner")
    ])
    
    return InlineKeyboardMarkup(inline_keyboard=keyboard)


def get_banner_actions_keyboard(banner_id):
    """Banner harakatlari"""
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="✏️ Tahrirlash", callback_data=f"edit_banner_{banner_id}"),
                InlineKeyboardButton(text="❌ O'chirish", callback_data=f"delete_banner_{banner_id}")
            ],
            [
                InlineKeyboardButton(text="🔙 Orqaga", callback_data="back_to_banners")
            ]
        ]
    )
    return keyboard


def get_orders_filter_keyboard():
    """Buyurtmalar filteri"""
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="⏳ Pending", callback_data="orders_pending"),
                InlineKeyboardButton(text="✅ Confirmed", callback_data="orders_confirmed")
            ],
            [
                InlineKeyboardButton(text="👨‍🍳 Cooking", callback_data="orders_cooking"),
                InlineKeyboardButton(text="🚗 Delivering", callback_data="orders_delivering")
            ],
            [
                InlineKeyboardButton(text="📋 Hammasi", callback_data="orders_all")
            ]
        ]
    )
    return keyboard


def get_broadcast_confirm_keyboard():
    """Broadcast tasdiqlanishi"""
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="✅ Ha, yuborish", callback_data="broadcast_confirm"),
                InlineKeyboardButton(text="❌ Bekor qilish", callback_data="broadcast_cancel")
            ]
        ]
    )
    return keyboard
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from middlewares.admin import AdminMiddleware
from keyboards.admin import (
    get_products_list_keyboard,
    get_product_actions_keyboard,
    get_edit_product_keyboard,
    get_confirm_delete_keyboard
)
from utils.admin_helpers import api_get, api_post, api_put, api_delete, format_price

router = Router()
router.message.middleware(AdminMiddleware())
router.callback_query.middleware(AdminMiddleware())


class ProductStates(StatesGroup):
    """Mahsulot holatlari"""
    waiting_for_name = State()
    waiting_for_price = State()
    waiting_for_description = State()
    waiting_for_image = State()
    waiting_for_category = State()


@router.message(F.text == "🍔 Mahsulotlar")
async def show_products(message: Message):
    """Mahsulotlar ro'yxati"""
    products = await api_get("/api/products")
    
    if not products:
        await message.answer("📭 Mahsulotlar yo'q")
        return
    
    await message.answer(
        f"🍔 <b>Mahsulotlar ({len(products)} ta)</b>\n\n"
        "Mahsulotni tanlang:",
        reply_markup=get_products_list_keyboard(products),
        parse_mode="HTML"
    )


@router.callback_query(F.data.startswith("product_"))
async def show_product_details(callback: CallbackQuery):
    """Mahsulot tafsiloti"""
    product_id = callback.data.split("_")[1]
    product = await api_get(f"/api/products/{product_id}")
    
    if not product:
        await callback.answer("❌ Mahsulot topilmadi", show_alert=True)
        return
    
    text = f"🍔 <b>{product['name_uz']}</b>\n\n"
    text += f"💰 Narx: {format_price(product['price'])}\n"
    text += f"📄 Tavsif: {product.get('description_uz', 'Yo\'q')}\n"
    text += f"🖼 Rasm: {'✅ Bor' if product.get('image_url') else '❌ Yo\'q'}\n"
    text += f"✅ Holat: {'Aktiv' if product['is_active'] else 'Nofaol'}"
    
    await callback.message.edit_text(
        text,
        reply_markup=get_product_actions_keyboard(product_id),
        parse_mode="HTML"
    )
    await callback.answer()


@router.callback_query(F.data.startswith("edit_product_"))
async def edit_product_menu(callback: CallbackQuery):
    """Mahsulot tahrirlash menyusi"""
    product_id = callback.data.split("_")[2]
    
    await callback.message.edit_text(
        "✏️ <b>Mahsulotni tahrirlash</b>\n\n"
        "Nima o'zgartirmoqchisiz?",
        reply_markup=get_edit_product_keyboard(product_id),
        parse_mode="HTML"
    )
    await callback.answer()


@router.callback_query(F.data.startswith("edit_name_"))
async def edit_name_start(callback: CallbackQuery, state: FSMContext):
    """Nom tahrirlash boshlash"""
    product_id = callback.data.split("_")[2]
    await state.update_data(product_id=product_id, field="name")
    await state.set_state(ProductStates.waiting_for_name)
    
    await callback.message.answer(
        "📝 Yangi nomni kiriting (o'zbekcha):"
    )
    await callback.answer()


@router.message(ProductStates.waiting_for_name)
async def edit_name_finish(message: Message, state: FSMContext):
    """Nom tahrirlash tugatish"""
    data = await state.get_data()
    product_id = data['product_id']
    
    result = await api_put(
        f"/api/products/{product_id}",
        {"name_uz": message.text, "name_ru": message.text}
    )
    
    if result:
        await message.answer("✅ Nom yangilandi!")
    else:
        await message.answer("❌ Xatolik yuz berdi")
    
    await state.clear()
    
    # Mahsulot tafsilotiga qaytish
    product = await api_get(f"/api/products/{product_id}")
    if product:
        text = f"🍔 <b>{product['name_uz']}</b>\n\n"
        text += f"💰 Narx: {format_price(product['price'])}\n"
        
        await message.answer(
            text,
            reply_markup=get_product_actions_keyboard(product_id),
            parse_mode="HTML"
        )


@router.callback_query(F.data.startswith("edit_price_"))
async def edit_price_start(callback: CallbackQuery, state: FSMContext):
    """Narx tahrirlash boshlash"""
    product_id = callback.data.split("_")[2]
    await state.update_data(product_id=product_id)
    await state.set_state(ProductStates.waiting_for_price)
    
    await callback.message.answer(
        "💰 Yangi narxni kiriting (faqat raqam):"
    )
    await callback.answer()


@router.message(ProductStates.waiting_for_price)
async def edit_price_finish(message: Message, state: FSMContext):
    """Narx tahrirlash tugatish"""
    data = await state.get_data()
    product_id = data['product_id']
    
    try:
        price = float(message.text)
        result = await api_put(
            f"/api/products/{product_id}",
            {"price": price}
        )
        
        if result:
            await message.answer("✅ Narx yangilandi!")
        else:
            await message.answer("❌ Xatolik yuz berdi")
    except ValueError:
        await message.answer("❌ Noto'g'ri format! Faqat raqam kiriting.")
    
    await state.clear()


@router.callback_query(F.data.startswith("delete_product_"))
async def delete_product_confirm(callback: CallbackQuery):
    """O'chirishni tasdiqlash"""
    product_id = callback.data.split("_")[2]
    
    await callback.message.edit_text(
        "❌ <b>Mahsulotni o'chirish</b>\n\n"
        "Rostdan ham o'chirmoqchimisiz?",
        reply_markup=get_confirm_delete_keyboard(product_id),
        parse_mode="HTML"
    )
    await callback.answer()


@router.callback_query(F.data.startswith("confirm_delete_"))
async def delete_product_execute(callback: CallbackQuery):
    """Mahsulotni o'chirish"""
    product_id = callback.data.split("_")[2]
    
    result = await api_delete(f"/api/products/{product_id}")
    
    if result:
        await callback.message.edit_text("✅ Mahsulot o'chirildi!")
        
        # Mahsulotlar ro'yxatiga qaytish
        products = await api_get("/api/products")
        if products:
            await callback.message.answer(
                f"🍔 <b>Mahsulotlar ({len(products)} ta)</b>",
                reply_markup=get_products_list_keyboard(products),
                parse_mode="HTML"
            )
    else:
        await callback.answer("❌ Xatolik yuz berdi", show_alert=True)


@router.callback_query(F.data == "back_to_products")
async def back_to_products(callback: CallbackQuery):
    """Mahsulotlar ro'yxatiga qaytish"""
    products = await api_get("/api/products")
    
    if products:
        await callback.message.edit_text(
            f"🍔 <b>Mahsulotlar ({len(products)} ta)</b>\n\n"
            "Mahsulotni tanlang:",
            reply_markup=get_products_list_keyboard(products),
            parse_mode="HTML"
        )
    await callback.answer()


@router.callback_query(F.data == "add_product")
async def add_product_start(callback: CallbackQuery, state: FSMContext):
    """Yangi mahsulot qo'shish"""
    await callback.message.answer(
        "➕ <b>Yangi mahsulot qo'shish</b>\n\n"
        "Mahsulot nomini kiriting:",
        parse_mode="HTML"
    )
    await state.set_state(ProductStates.waiting_for_name)
    await callback.answer()
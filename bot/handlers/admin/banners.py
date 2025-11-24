from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from middlewares.admin import AdminMiddleware
from keyboards.admin import get_banners_list_keyboard, get_banner_actions_keyboard
from utils.admin_helpers import api_get, api_post, api_delete

router = Router()
router.message.middleware(AdminMiddleware())
router.callback_query.middleware(AdminMiddleware())


class BannerStates(StatesGroup):
    """Banner holatlari"""
    waiting_for_title = State()
    waiting_for_image = State()
    waiting_for_link = State()


@router.message(F.text == "🖼 Promobanner")
async def show_banners(message: Message):
    """Bannerlar ro'yxati"""
    banners = await api_get("/api/banners")
    
    if not banners:
        await message.answer(
            "📭 Bannerlar yo'q\n\n"
            "Yangi banner qo'shish uchun tugmani bosing:",
            reply_markup=get_banners_list_keyboard([])
        )
        return
    
    await message.answer(
        f"🖼 <b>Promobanner ({len(banners)} ta)</b>\n\n"
        "Banner tanlang yoki yangisini qo'shing:",
        reply_markup=get_banners_list_keyboard(banners),
        parse_mode="HTML"
    )


@router.callback_query(F.data.startswith("banner_"))
async def show_banner_details(callback: CallbackQuery):
    """Banner tafsiloti"""
    banner_id = callback.data.split("_")[1]
    banner = await api_get(f"/api/banners/{banner_id}")
    
    if not banner:
        await callback.answer("❌ Banner topilmadi", show_alert=True)
        return
    
    text = f"🖼 <b>{banner['title']}</b>\n\n"
    text += f"🔗 Link: {banner.get('link_url', 'Yo\'q')}\n"
    text += f"✅ Holat: {'Aktiv' if banner['is_active'] else 'Nofaol'}\n"
    text += f"📅 Yaratilgan: {banner['created_at'][:10]}"
    
    await callback.message.edit_text(
        text,
        reply_markup=get_banner_actions_keyboard(banner_id),
        parse_mode="HTML"
    )
    await callback.answer()


@router.callback_query(F.data == "add_banner")
async def add_banner_start(callback: CallbackQuery, state: FSMContext):
    """Yangi banner qo'shish boshlash"""
    await callback.message.answer(
        "➕ <b>Yangi banner qo'shish</b>\n\n"
        "1️⃣ Banner nomini kiriting:",
        parse_mode="HTML"
    )
    await state.set_state(BannerStates.waiting_for_title)
    await callback.answer()


@router.message(BannerStates.waiting_for_title)
async def add_banner_get_title(message: Message, state: FSMContext):
    """Banner nomi"""
    await state.update_data(title=message.text)
    await message.answer(
        "2️⃣ Banner rasm URL'ini kiriting:\n\n"
        "Misol: https://example.com/banner.jpg"
    )
    await state.set_state(BannerStates.waiting_for_image)


@router.message(BannerStates.waiting_for_image)
async def add_banner_get_image(message: Message, state: FSMContext):
    """Banner rasm URL"""
    await state.update_data(image_url=message.text)
    await message.answer(
        "3️⃣ Banner link URL'ini kiriting (ixtiyoriy):\n\n"
        "Yoki /skip yozing"
    )
    await state.set_state(BannerStates.waiting_for_link)


@router.message(BannerStates.waiting_for_link)
async def add_banner_finish(message: Message, state: FSMContext):
    """Banner qo'shishni tugatish"""
    data = await state.get_data()
    
    link_url = None if message.text == "/skip" else message.text
    
    banner_data = {
        "title": data['title'],
        "image_url": data['image_url'],
        "link_url": link_url
    }
    
    result = await api_post("/api/banners", banner_data)
    
    if result:
        await message.answer("✅ Banner qo'shildi!")
        
        # Bannerlar ro'yxatiga qaytish
        banners = await api_get("/api/banners")
        if banners:
            await message.answer(
                f"🖼 <b>Promobanner ({len(banners)} ta)</b>",
                reply_markup=get_banners_list_keyboard(banners),
                parse_mode="HTML"
            )
    else:
        await message.answer("❌ Xatolik yuz berdi")
    
    await state.clear()


@router.callback_query(F.data.startswith("delete_banner_"))
async def delete_banner(callback: CallbackQuery):
    """Banner o'chirish"""
    banner_id = callback.data.split("_")[2]
    
    result = await api_delete(f"/api/banners/{banner_id}")
    
    if result:
        await callback.message.edit_text("✅ Banner o'chirildi!")
        
        # Bannerlar ro'yxatiga qaytish
        banners = await api_get("/api/banners")
        if banners:
            await callback.message.answer(
                f"🖼 <b>Promobanner ({len(banners)} ta)</b>",
                reply_markup=get_banners_list_keyboard(banners),
                parse_mode="HTML"
            )
    else:
        await callback.answer("❌ Xatolik yuz berdi", show_alert=True)


@router.callback_query(F.data == "back_to_banners")
async def back_to_banners(callback: CallbackQuery):
    """Bannerlar ro'yxatiga qaytish"""
    banners = await api_get("/api/banners")
    
    if banners:
        await callback.message.edit_text(
            f"🖼 <b>Promobanner ({len(banners)} ta)</b>\n\n"
            "Banner tanlang:",
            reply_markup=get_banners_list_keyboard(banners),
            parse_mode="HTML"
        )
    await callback.answer()
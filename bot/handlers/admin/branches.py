from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from middlewares.admin import AdminMiddleware
from keyboards.admin import (
    get_branches_list_keyboard,
    get_branch_actions_keyboard,
    get_edit_branch_keyboard
)
from utils.admin_helpers import api_get, api_post, api_put, api_delete

router = Router()
router.message.middleware(AdminMiddleware())
router.callback_query.middleware(AdminMiddleware())


class BranchStates(StatesGroup):
    """Filial holatlari"""
    waiting_for_name = State()
    waiting_for_address = State()
    waiting_for_phone = State()
    waiting_for_hours = State()
    waiting_for_lat = State()
    waiting_for_lon = State()


@router.message(F.text == "🏢 Filiallar")
async def show_branches(message: Message):
    """Filiallar ro'yxati"""
    branches = await api_get("/api/branches")
    
    if not branches:
        await message.answer(
            "📭 Filiallar yo'q\n\n"
            "Yangi filial qo'shish uchun tugmani bosing:",
            reply_markup=get_branches_list_keyboard([])
        )
        return
    
    await message.answer(
        f"🏢 <b>Filiallar ({len(branches)} ta)</b>\n\n"
        "Filial tanlang yoki yangisini qo'shing:",
        reply_markup=get_branches_list_keyboard(branches),
        parse_mode="HTML"
    )


@router.callback_query(F.data.startswith("branch_"))
async def show_branch_details(callback: CallbackQuery):
    """Filial tafsiloti"""
    branch_id = callback.data.split("_")[1]
    branch = await api_get(f"/api/branches/{branch_id}")
    
    if not branch:
        await callback.answer("❌ Filial topilmadi", show_alert=True)
        return
    
    text = f"🏢 <b>{branch['name_uz']}</b>\n\n"
    text += f"📍 Manzil: {branch['address_uz']}\n"
    text += f"📞 Telefon: {branch.get('phone', 'Yo\'q')}\n"
    text += f"⏰ Ish vaqti: {branch['work_hours']}\n"
    text += f"📏 Yetkazish radiusi: {branch['delivery_radius']} km\n"
    text += f"✅ Holat: {'Aktiv' if branch['is_active'] else 'Nofaol'}"
    
    await callback.message.edit_text(
        text,
        reply_markup=get_branch_actions_keyboard(branch_id),
        parse_mode="HTML"
    )
    await callback.answer()


@router.callback_query(F.data.startswith("edit_branch_") and not F.data.contains("_name_") and not F.data.contains("_address_") and not F.data.contains("_phone_") and not F.data.contains("_hours_"))
async def edit_branch_menu(callback: CallbackQuery):
    """Filial tahrirlash menyusi"""
    branch_id = callback.data.split("_")[2]
    
    await callback.message.edit_text(
        "✏️ <b>Filialni tahrirlash</b>\n\n"
        "Nima o'zgartirmoqchisiz?",
        reply_markup=get_edit_branch_keyboard(branch_id),
        parse_mode="HTML"
    )
    await callback.answer()


@router.callback_query(F.data.startswith("edit_branch_name_"))
async def edit_branch_name_start(callback: CallbackQuery, state: FSMContext):
    """Filial nomi tahrirlash"""
    branch_id = callback.data.split("_")[3]
    await state.update_data(branch_id=branch_id)
    await state.set_state(BranchStates.waiting_for_name)
    
    await callback.message.answer("📝 Yangi nomni kiriting:")
    await callback.answer()


@router.message(BranchStates.waiting_for_name)
async def edit_branch_name_finish(message: Message, state: FSMContext):
    """Filial nomi yangilash"""
    data = await state.get_data()
    branch_id = data['branch_id']
    
    result = await api_put(
        f"/api/branches/{branch_id}",
        {"name_uz": message.text, "name_ru": message.text}
    )
    
    if result:
        await message.answer("✅ Nom yangilandi!")
        
        # Filial tafsilotiga qaytish
        branch = await api_get(f"/api/branches/{branch_id}")
        if branch:
            text = f"🏢 <b>{branch['name_uz']}</b>\n\n"
            text += f"📍 {branch['address_uz']}"
            
            await message.answer(
                text,
                reply_markup=get_branch_actions_keyboard(branch_id),
                parse_mode="HTML"
            )
    else:
        await message.answer("❌ Xatolik yuz berdi")
    
    await state.clear()


@router.callback_query(F.data.startswith("edit_branch_phone_"))
async def edit_branch_phone_start(callback: CallbackQuery, state: FSMContext):
    """Telefon tahrirlash"""
    branch_id = callback.data.split("_")[3]
    await state.update_data(branch_id=branch_id)
    await state.set_state(BranchStates.waiting_for_phone)
    
    await callback.message.answer("📞 Yangi telefon raqamni kiriting:")
    await callback.answer()


@router.message(BranchStates.waiting_for_phone)
async def edit_branch_phone_finish(message: Message, state: FSMContext):
    """Telefon yangilash"""
    data = await state.get_data()
    branch_id = data['branch_id']
    
    result = await api_put(
        f"/api/branches/{branch_id}",
        {"phone": message.text}
    )
    
    if result:
        await message.answer("✅ Telefon yangilandi!")
    else:
        await message.answer("❌ Xatolik yuz berdi")
    
    await state.clear()


@router.callback_query(F.data.startswith("delete_branch_"))
async def delete_branch(callback: CallbackQuery):
    """Filial o'chirish"""
    branch_id = callback.data.split("_")[2]
    
    result = await api_delete(f"/api/branches/{branch_id}")
    
    if result:
        await callback.message.edit_text("✅ Filial o'chirildi!")
        
        # Filiallar ro'yxatiga qaytish
        branches = await api_get("/api/branches")
        if branches:
            await callback.message.answer(
                f"🏢 <b>Filiallar ({len(branches)} ta)</b>",
                reply_markup=get_branches_list_keyboard(branches),
                parse_mode="HTML"
            )
    else:
        await callback.answer("❌ Xatolik yuz berdi", show_alert=True)


@router.callback_query(F.data == "back_to_branches")
async def back_to_branches(callback: CallbackQuery):
    """Filiallar ro'yxatiga qaytish"""
    branches = await api_get("/api/branches")
    
    if branches:
        await callback.message.edit_text(
            f"🏢 <b>Filiallar ({len(branches)} ta)</b>\n\n"
            "Filial tanlang:",
            reply_markup=get_branches_list_keyboard(branches),
            parse_mode="HTML"
        )
    await callback.answer()


@router.callback_query(F.data == "add_branch")
async def add_branch_start(callback: CallbackQuery, state: FSMContext):
    """Yangi filial qo'shish"""
    await callback.message.answer(
        "➕ <b>Yangi filial qo'shish</b>\n\n"
        "1️⃣ Filial nomini kiriting:",
        parse_mode="HTML"
    )
    await state.set_state(BranchStates.waiting_for_name)
    await state.update_data(creating_new=True)
    await callback.answer()
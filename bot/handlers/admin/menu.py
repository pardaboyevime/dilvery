from aiogram import Router, F
from aiogram.filters import Command
from aiogram.types import Message
from middlewares.admin import AdminMiddleware, is_admin
from keyboards.admin import get_admin_menu_keyboard

router = Router()
router.message.middleware(AdminMiddleware())


@router.message(Command("admin"))
async def cmd_admin(message: Message):
    """Admin panel ochish"""
    if not is_admin(message.from_user.id):
        await message.answer("❌ Bu buyruq faqat adminlar uchun!")
        return
    
    await message.answer(
        "🔐 <b>Admin Panel</b>\n\n"
        "Quyidagi bo'limlardan birini tanlang:",
        reply_markup=get_admin_menu_keyboard(),
        parse_mode="HTML"
    )


@router.message(F.text == "🔙 Orqaga")
async def back_to_main(message: Message):
    """Asosiy menyuga qaytish"""
    from keyboards.inline import get_main_keyboard
    
    await message.answer(
        "🏠 Asosiy menyu",
        reply_markup=get_main_keyboard("uz")
    )
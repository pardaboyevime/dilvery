from aiogram import Router, F, Bot
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from middlewares.admin import AdminMiddleware
from keyboards.admin import get_broadcast_confirm_keyboard
from utils.admin_helpers import api_get
import asyncio

router = Router()
router.message.middleware(AdminMiddleware())
router.callback_query.middleware(AdminMiddleware())


class BroadcastStates(StatesGroup):
    """Broadcast holatlari"""
    waiting_for_message = State()


@router.message(F.text == "📢 Xabar yuborish")
async def start_broadcast(message: Message, state: FSMContext):
    """Broadcast boshlash"""
    await message.answer(
        "📢 <b>Xabar yuborish</b>\n\n"
        "Barcha foydalanuvchilarga yuboriladigan xabar matnini kiriting:\n\n"
        "⚠️ Diqqat: Bu xabar barcha foydalanuvchilarga yuboriladi!",
        parse_mode="HTML"
    )
    await state.set_state(BroadcastStates.waiting_for_message)


@router.message(BroadcastStates.waiting_for_message)
async def broadcast_preview(message: Message, state: FSMContext):
    """Broadcast xabarini ko'rish va tasdiqlash"""
    await state.update_data(broadcast_text=message.text)
    
    preview_text = f"📢 <b>Xabar ko'rinishi:</b>\n\n{message.text}\n\n"
    preview_text += "Rostdan ham barcha foydalanuvchilarga yubormoqchimisiz?"
    
    await message.answer(
        preview_text,
        reply_markup=get_broadcast_confirm_keyboard(),
        parse_mode="HTML"
    )


@router.callback_query(F.data == "broadcast_confirm")
async def broadcast_send(callback: CallbackQuery, state: FSMContext, bot: Bot):
    """Broadcast yuborish"""
    data = await state.get_data()
    broadcast_text = data.get('broadcast_text')
    
    if not broadcast_text:
        await callback.answer("❌ Xabar topilmadi", show_alert=True)
        return
    
    await callback.message.edit_text("📤 Xabar yuborilmoqda...\n\nIltimos kuting...")
    
    # Barcha foydalanuvchilarni olish
    users = await api_get("/api/users/all")
    
    if not users:
        await callback.message.edit_text("❌ Foydalanuvchilar topilmadi")
        await state.clear()
        return
    
    # Yuborish statistikasi
    sent_count = 0
    failed_count = 0
    
    for user in users:
        try:
            await bot.send_message(
                chat_id=user['telegram_id'],
                text=broadcast_text
            )
            sent_count += 1
            
            # Telegram limitlariga rioya qilish (30 msg/sec)
            await asyncio.sleep(0.05)
            
        except Exception as e:
            failed_count += 1
            print(f"Failed to send to {user['telegram_id']}: {e}")
    
    # Natija
    result_text = f"✅ <b>Xabar yuborildi!</b>\n\n"
    result_text += f"📤 Yuborildi: {sent_count} ta\n"
    result_text += f"❌ Xatolik: {failed_count} ta\n"
    result_text += f"📊 Jami: {len(users)} ta"
    
    await callback.message.edit_text(result_text, parse_mode="HTML")
    await state.clear()
    await callback.answer()


@router.callback_query(F.data == "broadcast_cancel")
async def broadcast_cancel(callback: CallbackQuery, state: FSMContext):
    """Broadcast bekor qilish"""
    await callback.message.edit_text("❌ Xabar yuborish bekor qilindi")
    await state.clear()
    await callback.answer()
from aiogram import Router
from aiogram.types import Message, InlineKeyboardMarkup, InlineKeyboardButton, CallbackQuery
from bot.utils.texts import get_text

router = Router()

@router.callback_query(lambda c: c.data == "go_to_channel")
async def go_to_channel_handler(callback: CallbackQuery):
    """Kanalga o'tish tugmasi bosilganda kanalga yo'naltirish"""
    channel_url = "https://t.me/movelink_channel"

    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="📢 Kanalga o'tish / Перейти в канал / Go to channel", url=channel_url)]
    ])

    try:
        await callback.message.edit_text(
            "👉 Quyidagi tugma orqali kanalga o'tishingiz mumkin:",
            reply_markup=keyboard
        )
    except:
        await callback.message.answer(
            "👉 Quyidagi tugma orqali kanalga o'tishingiz mumkin:",
            reply_markup=keyboard
        )





@router.message(lambda m: m.text and m.text.lower() in ["📢 go to channel", "📢 перейти в канал", "📢 kanalga o'tish"])
async def channel_command_handler(message: Message):
    channel_url = "https://t.me/movelink_channel"
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="📢 Kanalga o'tish / Перейти в канал / Go to channel", url=channel_url)]
    ])
    await message.answer(
        "👉 Quyidagi tugma orqali rasmiy kanalga a'zo bo'ling:",
        reply_markup=keyboard
    )
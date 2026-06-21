from aiogram.types import (
    ReplyKeyboardMarkup, KeyboardButton,
    InlineKeyboardMarkup, InlineKeyboardButton
)
from aiogram.utils.keyboard import ReplyKeyboardBuilder, InlineKeyboardBuilder


def main_menu_keyboard() -> ReplyKeyboardMarkup:
    builder = ReplyKeyboardBuilder()
    builder.row(
        KeyboardButton(text="📥 Video Yüklə"),
        KeyboardButton(text="📊 Hesabım"),
    )
    builder.row(
        KeyboardButton(text="ℹ️ Kömək"),
        KeyboardButton(text="📞 Əlaqə"),
    )
    return builder.as_markup(resize_keyboard=True, persistent=True)


def cancel_keyboard() -> ReplyKeyboardMarkup:
    builder = ReplyKeyboardBuilder()
    builder.add(KeyboardButton(text="❌ Ləğv et"))
    return builder.as_markup(resize_keyboard=True)


def back_to_menu_keyboard() -> ReplyKeyboardMarkup:
    builder = ReplyKeyboardBuilder()
    builder.add(KeyboardButton(text="🏠 Ana Menyu"))
    return builder.as_markup(resize_keyboard=True)


def confirm_download_keyboard(url: str) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text="✅ Yüklə", callback_data=f"download_confirm"),
        InlineKeyboardButton(text="❌ Ləğv et", callback_data="download_cancel"),
    )
    return builder.as_markup()


def platform_info_keyboard() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    platforms = [
        ("▶️ YouTube", "info_youtube"),
        ("📸 Instagram", "info_instagram"),
        ("📌 Pinterest", "info_pinterest"),
        ("👍 Facebook", "info_facebook"),
        ("🐦 X (Twitter)", "info_twitter"),
    ]
    for name, data in platforms:
        builder.add(InlineKeyboardButton(text=name, callback_data=data))
    builder.adjust(2)
    return builder.as_markup()

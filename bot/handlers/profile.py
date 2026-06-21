from aiogram import Router, F
from aiogram.types import Message
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime

from database.repositories import UserRepository
from bot.keyboards import main_menu_keyboard
from bot.utils.messages import PROFILE_INFO, HELP_TEXT, CONTACT_TEXT

router = Router()


def fmt_dt(dt: datetime) -> str:
    if not dt:
        return "—"
    return dt.strftime("%d.%m.%Y %H:%M")


@router.message(F.text == "📊 Hesabım")
async def profile_handler(message: Message, session: AsyncSession):
    user_repo = UserRepository(session)
    user = await user_repo.get_by_telegram_id(message.from_user.id)

    if not user:
        await message.answer("❌ Xəta. /start yazın.")
        return

    username = f"@{user.username}" if user.username else "—"

    text = PROFILE_INFO.format(
        telegram_id=user.telegram_id,
        full_name=user.full_name,
        username=username,
        total_downloads=user.total_downloads,
        created_at=fmt_dt(user.created_at),
        last_used_at=fmt_dt(user.last_used_at),
    )

    await message.answer(text, parse_mode="HTML", reply_markup=main_menu_keyboard())


@router.message(F.text == "ℹ️ Kömək")
async def help_handler(message: Message):
    await message.answer(HELP_TEXT, parse_mode="HTML", reply_markup=main_menu_keyboard())


@router.message(F.text == "📞 Əlaqə")
async def contact_handler(message: Message):
    await message.answer(CONTACT_TEXT, parse_mode="HTML", reply_markup=main_menu_keyboard())

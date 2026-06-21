import logging
from datetime import datetime
from aiogram import Router, F
from aiogram.filters import CommandStart, Command
from aiogram.types import Message
from sqlalchemy.ext.asyncio import AsyncSession

from database.repositories import UserRepository
from bot.keyboards import main_menu_keyboard
from bot.utils.messages import WELCOME_NEW, WELCOME_BACK, BLOCKED_USER

router = Router()
logger = logging.getLogger(__name__)
activity_logger = logging.getLogger("activity")


@router.message(CommandStart())
async def start_handler(message: Message, session: AsyncSession):
    user_repo = UserRepository(session)
    tg_user = message.from_user

    user, is_new = await user_repo.get_or_create(
        telegram_id=tg_user.id,
        username=tg_user.username,
        full_name=tg_user.full_name,
    )

    if user.is_blocked:
        await message.answer(BLOCKED_USER, parse_mode="HTML")
        return

    if is_new:
        activity_logger.info(f"NEW_USER | id={tg_user.id} | name={tg_user.full_name} | username=@{tg_user.username}")
        text = WELCOME_NEW.format(name=tg_user.first_name)
    else:
        text = WELCOME_BACK.format(name=tg_user.first_name)

    await message.answer(text, parse_mode="HTML", reply_markup=main_menu_keyboard())


@router.message(F.text == "🏠 Ana Menyu")
async def back_to_menu(message: Message, session: AsyncSession):
    user_repo = UserRepository(session)
    user = await user_repo.get_by_telegram_id(message.from_user.id)

    if user and user.is_blocked:
        await message.answer(BLOCKED_USER, parse_mode="HTML")
        return

    await message.answer(
        f"🏠 <b>Ana Menyu</b>\n\nNə etmək istəyirsiniz?",
        parse_mode="HTML",
        reply_markup=main_menu_keyboard()
    )

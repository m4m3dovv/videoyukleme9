import os
import logging
from datetime import datetime
from aiogram import Router, F
from aiogram.types import Message, FSInputFile, CallbackQuery
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from sqlalchemy.ext.asyncio import AsyncSession

from database.repositories import UserRepository, DownloadRepository
from database.models import DownloadStatusEnum, PlatformEnum
from bot.keyboards import main_menu_keyboard, cancel_keyboard
from bot.services.downloader import download_video, detect_platform, is_valid_url, Platform
from bot.utils.messages import (
    ASK_FOR_LINK, INVALID_URL, UNSUPPORTED_PLATFORM,
    CHECKING_LINK, DOWNLOADING_VIDEO, PROCESSING_VIDEO, SENDING_VIDEO,
    DOWNLOAD_SUCCESS, DOWNLOAD_ERROR, DAILY_LIMIT_REACHED, FILE_TOO_LARGE,
    CANCELLED, PLATFORM_NAMES, format_file_size
)
from config import settings

router = Router()
logger = logging.getLogger(__name__)
download_logger = logging.getLogger("downloads")


class DownloadState(StatesGroup):
    waiting_for_link = State()


@router.message(F.text == "📥 Video Yüklə")
async def ask_for_link(message: Message, state: FSMContext, session: AsyncSession):
    user_repo = UserRepository(session)
    user = await user_repo.get_by_telegram_id(message.from_user.id)

    if not user:
        await message.answer("Xəta baş verdi. /start yazın.")
        return

    if user.is_blocked:
        await message.answer("🚫 Hesabınız bloklanıb.", parse_mode="HTML")
        return

    await state.set_state(DownloadState.waiting_for_link)
    await message.answer(ASK_FOR_LINK, parse_mode="HTML", reply_markup=cancel_keyboard())


@router.message(F.text == "❌ Ləğv et")
async def cancel_download(message: Message, state: FSMContext):
    await state.clear()
    await message.answer(CANCELLED, parse_mode="HTML", reply_markup=main_menu_keyboard())


@router.message(DownloadState.waiting_for_link)
async def process_link(message: Message, state: FSMContext, session: AsyncSession):
    url = message.text.strip() if message.text else ""

    # Check cancel
    if url == "❌ Ləğv et":
        await state.clear()
        await message.answer(CANCELLED, parse_mode="HTML", reply_markup=main_menu_keyboard())
        return

    user_repo = UserRepository(session)
    download_repo = DownloadRepository(session)

    user = await user_repo.get_by_telegram_id(message.from_user.id)
    if not user:
        await message.answer("Xəta. /start yazın.")
        return

    # Step 1: Validate URL
    status_msg = await message.answer(CHECKING_LINK, parse_mode="HTML")

    if not is_valid_url(url):
        await status_msg.edit_text(INVALID_URL, parse_mode="HTML")
        return

    # Detect platform
    platform = detect_platform(url)
    if platform == Platform.UNKNOWN:
        await status_msg.edit_text(UNSUPPORTED_PLATFORM, parse_mode="HTML")
        return

    # Check daily limit
    today_count = await download_repo.count_today_by_user(user.id)
    if today_count >= settings.MAX_DOWNLOADS_PER_DAY:
        await status_msg.edit_text(
            DAILY_LIMIT_REACHED.format(limit=settings.MAX_DOWNLOADS_PER_DAY),
            parse_mode="HTML"
        )
        return

    # Create download record
    platform_enum = PlatformEnum(platform.value)
    download = await download_repo.create(user.id, url, platform_enum)
    await session.commit()

    # Step 2: Download
    await status_msg.edit_text(DOWNLOADING_VIDEO, parse_mode="HTML")
    download_logger.info(
        f"DOWNLOAD_START | user={message.from_user.id} | platform={platform.value} | url={url[:80]}"
    )

    file_path, error = await download_video(url)

    if error or not file_path:
        await download_repo.update_status(
            download.id, DownloadStatusEnum.failed, error_message=error
        )
        await session.commit()
        await status_msg.edit_text(
            DOWNLOAD_ERROR.format(error=error or "Naməlum xəta"),
            parse_mode="HTML"
        )
        download_logger.error(f"DOWNLOAD_FAIL | user={message.from_user.id} | error={error}")
        return

    try:
        # Step 3: Check file size
        await status_msg.edit_text(PROCESSING_VIDEO, parse_mode="HTML")
        file_size = os.path.getsize(file_path)

        if file_size > 50 * 1024 * 1024:  # 50MB Telegram limit
            os.remove(file_path)
            await download_repo.update_status(
                download.id, DownloadStatusEnum.failed,
                error_message="Fayl çox böyükdür"
            )
            await session.commit()
            await status_msg.edit_text(
                FILE_TOO_LARGE.format(max_size=50), parse_mode="HTML"
            )
            return

        # Step 4: Send to user
        await status_msg.edit_text(SENDING_VIDEO, parse_mode="HTML")

        video_file = FSInputFile(file_path)
        caption = DOWNLOAD_SUCCESS.format(
            size=format_file_size(file_size),
            platform=PLATFORM_NAMES.get(platform.value, platform.value)
        )

        await message.answer_video(
            video=video_file,
            caption=caption,
            parse_mode="HTML",
            reply_markup=main_menu_keyboard(),
        )

        # Update records
        await download_repo.update_status(
            download.id, DownloadStatusEnum.completed, file_size=file_size
        )
        await user_repo.increment_downloads(message.from_user.id)
        await session.commit()

        await status_msg.delete()
        await state.clear()

        download_logger.info(
            f"DOWNLOAD_SUCCESS | user={message.from_user.id} | "
            f"platform={platform.value} | size={format_file_size(file_size)}"
        )

    except Exception as e:
        logger.exception(f"Video göndərmə xətası: {e}")
        await download_repo.update_status(
            download.id, DownloadStatusEnum.failed, error_message=str(e)
        )
        await session.commit()
        await status_msg.edit_text(
            DOWNLOAD_ERROR.format(error="Video göndərilərkən xəta baş verdi"),
            parse_mode="HTML"
        )
    finally:
        if file_path and os.path.exists(file_path):
            try:
                os.remove(file_path)
            except Exception:
                pass

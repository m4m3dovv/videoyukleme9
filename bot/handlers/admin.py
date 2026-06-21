import logging
from aiogram import Router, F
from aiogram.filters import Command
from aiogram.types import Message
from sqlalchemy.ext.asyncio import AsyncSession

from database.repositories import UserRepository, DownloadRepository
from config import settings

router = Router()
logger = logging.getLogger(__name__)


def is_admin(user_id: int) -> bool:
    return user_id in settings.admin_ids_list


@router.message(Command("stats"))
async def admin_stats(message: Message, session: AsyncSession):
    if not is_admin(message.from_user.id):
        return

    user_repo = UserRepository(session)
    dl_repo = DownloadRepository(session)

    total_users = await user_repo.count_total()
    active_users = await user_repo.count_active()
    total_downloads = await dl_repo.count_total()
    today_downloads = await dl_repo.count_today_total()
    platform_stats = await dl_repo.count_by_platform()

    platform_text = "\n".join(
        f"  • {k}: {v}" for k, v in platform_stats.items()
    ) or "  Məlumat yoxdur"

    await message.answer(
        f"📊 <b>Bot Statistikası</b>\n\n"
        f"👥 Ümumi istifadəçi: <b>{total_users}</b>\n"
        f"✅ Aktiv istifadəçi: <b>{active_users}</b>\n"
        f"📥 Ümumi yükləmə: <b>{total_downloads}</b>\n"
        f"📅 Bu günki yükləmə: <b>{today_downloads}</b>\n\n"
        f"🌐 <b>Platformalara görə:</b>\n{platform_text}",
        parse_mode="HTML"
    )


@router.message(Command("block"))
async def admin_block(message: Message, session: AsyncSession):
    if not is_admin(message.from_user.id):
        return

    args = message.text.split()
    if len(args) < 2:
        await message.answer("❌ İstifadə: /block <telegram_id>")
        return

    try:
        target_id = int(args[1])
    except ValueError:
        await message.answer("❌ Düzgün ID daxil edin")
        return

    user_repo = UserRepository(session)
    success = await user_repo.block(target_id)
    await session.commit()

    if success:
        await message.answer(f"✅ İstifadəçi {target_id} bloklandı")
        logger.info(f"ADMIN_BLOCK | admin={message.from_user.id} | target={target_id}")
    else:
        await message.answer(f"❌ İstifadəçi {target_id} tapılmadı")


@router.message(Command("unblock"))
async def admin_unblock(message: Message, session: AsyncSession):
    if not is_admin(message.from_user.id):
        return

    args = message.text.split()
    if len(args) < 2:
        await message.answer("❌ İstifadə: /unblock <telegram_id>")
        return

    try:
        target_id = int(args[1])
    except ValueError:
        await message.answer("❌ Düzgün ID daxil edin")
        return

    user_repo = UserRepository(session)
    success = await user_repo.unblock(target_id)
    await session.commit()

    if success:
        await message.answer(f"✅ İstifadəçi {target_id} aktiv edildi")
    else:
        await message.answer(f"❌ İstifadəçi {target_id} tapılmadı")


@router.message(Command("user"))
async def admin_user_info(message: Message, session: AsyncSession):
    if not is_admin(message.from_user.id):
        return

    args = message.text.split()
    if len(args) < 2:
        await message.answer("❌ İstifadə: /user <telegram_id>")
        return

    try:
        target_id = int(args[1])
    except ValueError:
        await message.answer("❌ Düzgün ID daxil edin")
        return

    user_repo = UserRepository(session)
    user = await user_repo.get_by_telegram_id(target_id)

    if not user:
        await message.answer(f"❌ İstifadəçi {target_id} tapılmadı")
        return

    status = "🚫 Blok" if user.is_blocked else "✅ Aktiv"
    await message.answer(
        f"👤 <b>İstifadəçi Məlumatları</b>\n\n"
        f"🆔 ID: <code>{user.telegram_id}</code>\n"
        f"👤 Ad: {user.full_name}\n"
        f"📱 Username: @{user.username or '—'}\n"
        f"📥 Yükləmələr: {user.total_downloads}\n"
        f"📅 Qeydiyyat: {user.created_at.strftime('%d.%m.%Y %H:%M')}\n"
        f"⏰ Son aktivlik: {user.last_used_at.strftime('%d.%m.%Y %H:%M')}\n"
        f"📊 Status: {status}",
        parse_mode="HTML"
    )

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from database.db import get_session
from database.repositories import UserRepository, DownloadRepository
from admin.routers.auth import get_current_admin

router = APIRouter()


@router.get("/summary")
async def get_summary(
    session: AsyncSession = Depends(get_session),
    admin=Depends(get_current_admin)
):
    user_repo = UserRepository(session)
    dl_repo = DownloadRepository(session)

    total_users = await user_repo.count_total()
    active_users = await user_repo.count_active()
    total_downloads = await dl_repo.count_total()
    today_downloads = await dl_repo.count_today_total()
    platform_stats = await dl_repo.count_by_platform()

    return {
        "total_users": total_users,
        "active_users": active_users,
        "total_downloads": total_downloads,
        "today_downloads": today_downloads,
        "platform_stats": platform_stats,
    }

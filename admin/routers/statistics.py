from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from datetime import date, timedelta

from database.db import get_session
from database.models import Download, User, DownloadStatusEnum
from admin.routers.auth import get_current_admin

router = APIRouter()


@router.get("/downloads")
async def download_stats(
    days: int = 7,
    session: AsyncSession = Depends(get_session),
    admin=Depends(get_current_admin)
):
    results = []
    for i in range(days - 1, -1, -1):
        day = date.today() - timedelta(days=i)
        count_result = await session.execute(
            select(func.count(Download.id)).where(
                func.date(Download.created_at) == day
            )
        )
        results.append({
            "date": day.isoformat(),
            "downloads": count_result.scalar() or 0
        })
    return results


@router.get("/platforms")
async def platform_stats(
    session: AsyncSession = Depends(get_session),
    admin=Depends(get_current_admin)
):
    result = await session.execute(
        select(Download.platform, func.count(Download.id))
        .group_by(Download.platform)
    )
    return [{"platform": row[0].value if row[0] else "unknown", "count": row[1]} for row in result.all()]


@router.get("/users")
async def user_stats(
    days: int = 7,
    session: AsyncSession = Depends(get_session),
    admin=Depends(get_current_admin)
):
    results = []
    for i in range(days - 1, -1, -1):
        day = date.today() - timedelta(days=i)
        count_result = await session.execute(
            select(func.count(User.id)).where(
                func.date(User.created_at) == day
            )
        )
        results.append({
            "date": day.isoformat(),
            "new_users": count_result.scalar() or 0
        })
    return results

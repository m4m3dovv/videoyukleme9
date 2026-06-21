from datetime import datetime, date
from typing import Optional, List
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, update
from database.models import Download, DownloadStatusEnum, PlatformEnum, User


class DownloadRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def create(self, user_id: int, url: str, platform: PlatformEnum) -> Download:
        download = Download(
            user_id=user_id,
            url=url,
            platform=platform,
            status=DownloadStatusEnum.pending,
        )
        self.session.add(download)
        await self.session.flush()
        return download

    async def update_status(
        self,
        download_id: int,
        status: DownloadStatusEnum,
        file_size: Optional[float] = None,
        error_message: Optional[str] = None,
    ):
        values = {"status": status}
        if status == DownloadStatusEnum.completed:
            values["completed_at"] = datetime.utcnow()
        if file_size is not None:
            values["file_size"] = file_size
        if error_message:
            values["error_message"] = error_message

        await self.session.execute(
            update(Download).where(Download.id == download_id).values(**values)
        )

    async def count_today_by_user(self, user_id: int) -> int:
        today = date.today()
        result = await self.session.execute(
            select(func.count(Download.id)).where(
                Download.user_id == user_id,
                func.date(Download.created_at) == today,
                Download.status == DownloadStatusEnum.completed,
            )
        )
        return result.scalar() or 0

    async def count_today_total(self) -> int:
        today = date.today()
        result = await self.session.execute(
            select(func.count(Download.id)).where(
                func.date(Download.created_at) == today
            )
        )
        return result.scalar() or 0

    async def count_by_platform(self) -> dict:
        result = await self.session.execute(
            select(Download.platform, func.count(Download.id))
            .group_by(Download.platform)
        )
        return {row[0].value: row[1] for row in result.all()}

    async def count_total(self) -> int:
        result = await self.session.execute(select(func.count(Download.id)))
        return result.scalar() or 0

    async def get_recent(self, limit: int = 20) -> List[Download]:
        result = await self.session.execute(
            select(Download).order_by(Download.created_at.desc()).limit(limit)
        )
        return result.scalars().all()

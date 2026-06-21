from datetime import datetime
from typing import Optional, List
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, update
from database.models import User, Download


class UserRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_by_telegram_id(self, telegram_id: int) -> Optional[User]:
        result = await self.session.execute(
            select(User).where(User.telegram_id == telegram_id)
        )
        return result.scalar_one_or_none()

    async def create(self, telegram_id: int, username: Optional[str], full_name: str) -> User:
        user = User(
            telegram_id=telegram_id,
            username=username,
            full_name=full_name,
        )
        self.session.add(user)
        await self.session.flush()
        return user

    async def get_or_create(self, telegram_id: int, username: Optional[str], full_name: str) -> tuple[User, bool]:
        user = await self.get_by_telegram_id(telegram_id)
        if user:
            user.last_used_at = datetime.utcnow()
            if username:
                user.username = username
            user.full_name = full_name
            return user, False
        user = await self.create(telegram_id, username, full_name)
        return user, True

    async def block(self, telegram_id: int) -> bool:
        result = await self.session.execute(
            update(User).where(User.telegram_id == telegram_id).values(is_blocked=True)
        )
        return result.rowcount > 0

    async def unblock(self, telegram_id: int) -> bool:
        result = await self.session.execute(
            update(User).where(User.telegram_id == telegram_id).values(is_blocked=False)
        )
        return result.rowcount > 0

    async def increment_downloads(self, telegram_id: int):
        await self.session.execute(
            update(User)
            .where(User.telegram_id == telegram_id)
            .values(
                total_downloads=User.total_downloads + 1,
                last_used_at=datetime.utcnow()
            )
        )

    async def get_all(self, limit: int = 50, offset: int = 0) -> List[User]:
        result = await self.session.execute(
            select(User).order_by(User.created_at.desc()).limit(limit).offset(offset)
        )
        return result.scalars().all()

    async def count_total(self) -> int:
        result = await self.session.execute(select(func.count(User.id)))
        return result.scalar() or 0

    async def count_active(self) -> int:
        result = await self.session.execute(
            select(func.count(User.id)).where(User.is_active == True, User.is_blocked == False)
        )
        return result.scalar() or 0

    async def is_blocked(self, telegram_id: int) -> bool:
        result = await self.session.execute(
            select(User.is_blocked).where(User.telegram_id == telegram_id)
        )
        val = result.scalar_one_or_none()
        return val is True

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import BaseModel
from typing import List, Optional

from database.db import get_session
from database.repositories import UserRepository
from admin.routers.auth import get_current_admin

router = APIRouter()


class UserOut(BaseModel):
    id: int
    telegram_id: int
    username: Optional[str]
    full_name: str
    is_blocked: bool
    is_active: bool
    total_downloads: int
    created_at: str
    last_used_at: str

    class Config:
        from_attributes = True


@router.get("/", response_model=dict)
async def list_users(
    limit: int = 50,
    offset: int = 0,
    session: AsyncSession = Depends(get_session),
    admin=Depends(get_current_admin)
):
    user_repo = UserRepository(session)
    users = await user_repo.get_all(limit=limit, offset=offset)
    total = await user_repo.count_total()

    return {
        "total": total,
        "users": [
            {
                "id": u.id,
                "telegram_id": u.telegram_id,
                "username": u.username,
                "full_name": u.full_name,
                "is_blocked": u.is_blocked,
                "is_active": u.is_active,
                "total_downloads": u.total_downloads,
                "created_at": u.created_at.isoformat() if u.created_at else None,
                "last_used_at": u.last_used_at.isoformat() if u.last_used_at else None,
            }
            for u in users
        ]
    }


@router.get("/{telegram_id}")
async def get_user(
    telegram_id: int,
    session: AsyncSession = Depends(get_session),
    admin=Depends(get_current_admin)
):
    user_repo = UserRepository(session)
    user = await user_repo.get_by_telegram_id(telegram_id)
    if not user:
        raise HTTPException(status_code=404, detail="İstifadəçi tapılmadı")

    return {
        "id": user.id,
        "telegram_id": user.telegram_id,
        "username": user.username,
        "full_name": user.full_name,
        "is_blocked": user.is_blocked,
        "is_active": user.is_active,
        "total_downloads": user.total_downloads,
        "created_at": user.created_at.isoformat() if user.created_at else None,
        "last_used_at": user.last_used_at.isoformat() if user.last_used_at else None,
    }


@router.post("/{telegram_id}/block")
async def block_user(
    telegram_id: int,
    session: AsyncSession = Depends(get_session),
    admin=Depends(get_current_admin)
):
    user_repo = UserRepository(session)
    success = await user_repo.block(telegram_id)
    await session.commit()
    if not success:
        raise HTTPException(status_code=404, detail="İstifadəçi tapılmadı")
    return {"message": f"İstifadəçi {telegram_id} bloklandı"}


@router.post("/{telegram_id}/unblock")
async def unblock_user(
    telegram_id: int,
    session: AsyncSession = Depends(get_session),
    admin=Depends(get_current_admin)
):
    user_repo = UserRepository(session)
    success = await user_repo.unblock(telegram_id)
    await session.commit()
    if not success:
        raise HTTPException(status_code=404, detail="İstifadəçi tapılmadı")
    return {"message": f"İstifadəçi {telegram_id} aktiv edildi"}

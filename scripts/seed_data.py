"""
Test məlumatları yaratmaq üçün skript.
İstifadə: python scripts/seed_data.py
"""
import asyncio
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database.db import create_tables, AsyncSessionLocal
from database.models import User, Download, PlatformEnum, DownloadStatusEnum
from datetime import datetime, timedelta
import random


SAMPLE_USERS = [
    {"telegram_id": 111111111, "username": "elvin_az", "full_name": "Elvin Məmmədov"},
    {"telegram_id": 222222222, "username": "anar_tech", "full_name": "Anar Həsənov"},
    {"telegram_id": 333333333, "username": "nigar_baku", "full_name": "Nigar Əliyeva"},
    {"telegram_id": 444444444, "username": "tural_dev", "full_name": "Tural İsmayılov"},
    {"telegram_id": 555555555, "username": None, "full_name": "Rəşad Quliyev"},
]

SAMPLE_URLS = [
    ("https://youtube.com/watch?v=test1", PlatformEnum.youtube),
    ("https://instagram.com/reel/test1", PlatformEnum.instagram),
    ("https://pinterest.com/pin/test1", PlatformEnum.pinterest),
    ("https://facebook.com/video/test1", PlatformEnum.facebook),
    ("https://x.com/user/status/test1", PlatformEnum.twitter),
]


async def seed():
    await create_tables()
    async with AsyncSessionLocal() as session:
        # Create users
        users = []
        for u in SAMPLE_USERS:
            user = User(**u, total_downloads=random.randint(0, 50))
            user.created_at = datetime.utcnow() - timedelta(days=random.randint(1, 30))
            user.last_used_at = datetime.utcnow() - timedelta(hours=random.randint(1, 48))
            session.add(user)
            users.append(user)

        await session.flush()

        # Create downloads
        for user in users:
            for _ in range(random.randint(2, 10)):
                url, platform = random.choice(SAMPLE_URLS)
                dl = Download(
                    user_id=user.id,
                    url=url,
                    platform=platform,
                    status=random.choice([DownloadStatusEnum.completed, DownloadStatusEnum.failed]),
                    file_size=random.uniform(1_000_000, 40_000_000),
                    created_at=datetime.utcnow() - timedelta(hours=random.randint(1, 168)),
                )
                session.add(dl)

        await session.commit()
        print(f"✅ {len(SAMPLE_USERS)} istifadəçi və test yükləmələri yaradıldı!")


if __name__ == "__main__":
    asyncio.run(seed())

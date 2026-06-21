import os
from functools import lru_cache
from pydantic_settings import BaseSettings
from typing import List


class Settings(BaseSettings):
    # Telegram
    BOT_TOKEN: str
    ADMIN_IDS: str = ""

    # Database
    DATABASE_URL: str
    POSTGRES_HOST: str = "postgres"
    POSTGRES_PORT: int = 5432
    POSTGRES_DB: str = "videobot"
    POSTGRES_USER: str = "videobot_user"
    POSTGRES_PASSWORD: str = ""

    # Redis
    REDIS_URL: str = "redis://redis:6379/0"
    REDIS_HOST: str = "redis"
    REDIS_PORT: int = 6379
    REDIS_PASSWORD: str = ""

    # Admin Panel
    ADMIN_SECRET_KEY: str = "change_this_secret_key_in_production"
    ADMIN_USERNAME: str = "admin"
    ADMIN_PASSWORD: str = "admin123"

    # Rate Limiting
    RATE_LIMIT_MESSAGES: int = 5
    RATE_LIMIT_PERIOD: int = 60
    MAX_DOWNLOADS_PER_DAY: int = 20

    # File Settings
    MAX_FILE_SIZE_MB: int = 50
    DOWNLOAD_DIR: str = "/tmp/downloads"

    # Logging
    LOG_LEVEL: str = "INFO"
    LOG_DIR: str = "/app/logs"

    # App
    APP_ENV: str = "production"
    DEBUG: bool = False

    @property
    def admin_ids_list(self) -> List[int]:
        if not self.ADMIN_IDS:
            return []
        return [int(x.strip()) for x in self.ADMIN_IDS.split(",") if x.strip()]

    @property
    def max_file_size_bytes(self) -> int:
        return self.MAX_FILE_SIZE_MB * 1024 * 1024

    class Config:
        env_file = ".env"
        case_sensitive = True


@lru_cache()
def get_settings() -> Settings:
    return Settings()


settings = get_settings()

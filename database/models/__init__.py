from datetime import datetime
from sqlalchemy import (
    Column, Integer, BigInteger, String, Boolean, DateTime,
    ForeignKey, Text, Float, Enum as SAEnum
)
from sqlalchemy.orm import relationship, DeclarativeBase
import enum


class Base(DeclarativeBase):
    pass


class PlatformEnum(enum.Enum):
    youtube = "youtube"
    instagram = "instagram"
    pinterest = "pinterest"
    facebook = "facebook"
    twitter = "twitter"
    unknown = "unknown"


class DownloadStatusEnum(enum.Enum):
    pending = "pending"
    processing = "processing"
    completed = "completed"
    failed = "failed"


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    telegram_id = Column(BigInteger, unique=True, nullable=False, index=True)
    username = Column(String(255), nullable=True)
    full_name = Column(String(255), nullable=False)
    is_blocked = Column(Boolean, default=False)
    is_active = Column(Boolean, default=True)
    total_downloads = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)
    last_used_at = Column(DateTime, default=datetime.utcnow)

    downloads = relationship("Download", back_populates="user", lazy="dynamic")

    def __repr__(self):
        return f"<User(telegram_id={self.telegram_id}, full_name={self.full_name})>"


class Download(Base):
    __tablename__ = "downloads"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    url = Column(Text, nullable=False)
    platform = Column(SAEnum(PlatformEnum), default=PlatformEnum.unknown)
    file_size = Column(Float, nullable=True)
    status = Column(SAEnum(DownloadStatusEnum), default=DownloadStatusEnum.pending)
    error_message = Column(Text, nullable=True)
    duration = Column(Float, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    completed_at = Column(DateTime, nullable=True)

    user = relationship("User", back_populates="downloads")

    def __repr__(self):
        return f"<Download(id={self.id}, platform={self.platform}, status={self.status})>"


class Admin(Base):
    __tablename__ = "admins"

    id = Column(Integer, primary_key=True, autoincrement=True)
    username = Column(String(100), unique=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    last_login = Column(DateTime, nullable=True)

    def __repr__(self):
        return f"<Admin(username={self.username})>"


class Statistics(Base):
    __tablename__ = "statistics"

    id = Column(Integer, primary_key=True, autoincrement=True)
    date = Column(DateTime, nullable=False, index=True)
    total_users = Column(Integer, default=0)
    new_users = Column(Integer, default=0)
    total_downloads = Column(Integer, default=0)
    youtube_downloads = Column(Integer, default=0)
    instagram_downloads = Column(Integer, default=0)
    pinterest_downloads = Column(Integer, default=0)
    facebook_downloads = Column(Integer, default=0)
    twitter_downloads = Column(Integer, default=0)
    failed_downloads = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)


class AppSettings(Base):
    __tablename__ = "settings"

    id = Column(Integer, primary_key=True, autoincrement=True)
    key = Column(String(100), unique=True, nullable=False)
    value = Column(Text, nullable=True)
    description = Column(Text, nullable=True)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

import logging
from typing import Callable, Any, Awaitable
from aiogram import BaseMiddleware
from aiogram.types import Message, TelegramObject
from bot.services.cache import CacheService
from config import settings

logger = logging.getLogger(__name__)
activity_logger = logging.getLogger("activity")


class RateLimitMiddleware(BaseMiddleware):
    """Rate limiting: max N messages per period"""

    async def __call__(
        self,
        handler: Callable[[TelegramObject, dict], Awaitable[Any]],
        event: TelegramObject,
        data: dict,
    ) -> Any:
        if not isinstance(event, Message):
            return await handler(event, data)

        user_id = event.from_user.id if event.from_user else None
        if not user_id:
            return await handler(event, data)

        # Skip rate limit for admins
        if user_id in settings.admin_ids_list:
            return await handler(event, data)

        key = f"ratelimit:{user_id}"
        count = await CacheService.incr(key, ttl=settings.RATE_LIMIT_PERIOD)

        if count > settings.RATE_LIMIT_MESSAGES:
            logger.warning(f"Rate limit: user {user_id} - {count} messages")
            await event.answer(
                f"⚠️ <b>Çox sürətli!</b>\n\n"
                f"Zəhmət olmasa {settings.RATE_LIMIT_PERIOD} saniyə gözləyin.",
                parse_mode="HTML"
            )
            return

        return await handler(event, data)


class AntiSpamMiddleware(BaseMiddleware):
    """Anti-flood: block if same message repeated rapidly"""

    async def __call__(
        self,
        handler: Callable[[TelegramObject, dict], Awaitable[Any]],
        event: TelegramObject,
        data: dict,
    ) -> Any:
        if not isinstance(event, Message):
            return await handler(event, data)

        user_id = event.from_user.id if event.from_user else None
        if not user_id or not event.text:
            return await handler(event, data)

        import hashlib
        msg_hash = hashlib.md5(event.text.encode()).hexdigest()[:8]
        key = f"antispam:{user_id}:{msg_hash}"
        count = await CacheService.incr(key, ttl=10)

        if count > 3:
            await event.answer("⚠️ Eyni mesajı çox dəfə göndərdiniz. Zəhmət olmasa gözləyin.")
            return

        return await handler(event, data)


class UserActivityMiddleware(BaseMiddleware):
    """Log user activity"""

    async def __call__(
        self,
        handler: Callable[[TelegramObject, dict], Awaitable[Any]],
        event: TelegramObject,
        data: dict,
    ) -> Any:
        if isinstance(event, Message) and event.from_user:
            u = event.from_user
            activity_logger.info(
                f"USER_ACTION | id={u.id} | username=@{u.username} | "
                f"name={u.full_name} | text={event.text[:50] if event.text else '[media]'}"
            )
        return await handler(event, data)

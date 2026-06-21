from aiogram import Router
from .start import router as start_router
from .download import router as download_router
from .profile import router as profile_router
from .admin import router as admin_router

main_router = Router()
main_router.include_routers(
    start_router,
    download_router,
    profile_router,
    admin_router,
)

__all__ = ["main_router"]

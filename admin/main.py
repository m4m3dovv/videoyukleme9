import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse
from contextlib import asynccontextmanager
import logging

from admin.routers import users, statistics, auth, dashboard
from database import create_tables
from config import settings

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    await create_tables()
    logger.info("Admin Panel başladıldı")
    yield
    logger.info("Admin Panel dayandırıldı")


app = FastAPI(
    title="Video Downloader Bot - Admin Panel",
    description="Telegram Video Downloader Bot idarəetmə paneli",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(auth.router, prefix="/api/auth", tags=["Auth"])
app.include_router(dashboard.router, prefix="/api/dashboard", tags=["Dashboard"])
app.include_router(users.router, prefix="/api/users", tags=["Users"])
app.include_router(statistics.router, prefix="/api/statistics", tags=["Statistics"])


@app.get("/", response_class=HTMLResponse)
async def admin_ui():
    """Serve admin panel HTML"""
    html_path = os.path.join(os.path.dirname(__file__), "templates", "index.html")
    if os.path.exists(html_path):
        with open(html_path, "r", encoding="utf-8") as f:
            return f.read()
    return HTMLResponse("<h1>Admin Panel</h1><p>Template tapılmadı.</p>")


@app.get("/health")
async def health_check():
    return {"status": "ok", "service": "admin-panel"}

import asyncio
import os
import re
import logging
import tempfile
from typing import Optional, Tuple
from enum import Enum
from config import settings

logger = logging.getLogger(__name__)


class Platform(str, Enum):
    YOUTUBE = "youtube"
    INSTAGRAM = "instagram"
    PINTEREST = "pinterest"
    FACEBOOK = "facebook"
    TWITTER = "twitter"
    UNKNOWN = "unknown"


PLATFORM_PATTERNS = {
    Platform.YOUTUBE: [
        r"(?:https?://)?(?:www\.)?youtube\.com/watch\?v=",
        r"(?:https?://)?(?:www\.)?youtu\.be/",
        r"(?:https?://)?(?:www\.)?youtube\.com/shorts/",
    ],
    Platform.INSTAGRAM: [
        r"(?:https?://)?(?:www\.)?instagram\.com/(?:p|reel|tv)/",
        r"(?:https?://)?(?:www\.)?instagr\.am/",
    ],
    Platform.PINTEREST: [
        r"(?:https?://)?(?:www\.)?pinterest\.",
        r"(?:https?://)?pin\.it/",
    ],
    Platform.FACEBOOK: [
        r"(?:https?://)?(?:www\.)?facebook\.com/",
        r"(?:https?://)?(?:www\.)?fb\.watch/",
        r"(?:https?://)?(?:m\.)?facebook\.com/",
    ],
    Platform.TWITTER: [
        r"(?:https?://)?(?:www\.)?twitter\.com/",
        r"(?:https?://)?(?:www\.)?x\.com/",
        r"(?:https?://)?t\.co/",
    ],
}


def detect_platform(url: str) -> Platform:
    for platform, patterns in PLATFORM_PATTERNS.items():
        for pattern in patterns:
            if re.search(pattern, url, re.IGNORECASE):
                return platform
    return Platform.UNKNOWN


def is_valid_url(url: str) -> bool:
    pattern = re.compile(
        r'^https?://'
        r'(?:(?:[A-Z0-9](?:[A-Z0-9-]{0,61}[A-Z0-9])?\.)+[A-Z]{2,6}\.?|'
        r'localhost|'
        r'\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3})'
        r'(?::\d+)?'
        r'(?:/?|[/?]\S+)$', re.IGNORECASE)
    return bool(pattern.match(url))


async def download_video(url: str) -> Tuple[Optional[str], Optional[str]]:
    """
    Download video from URL using yt-dlp.
    Returns (file_path, error_message)
    """
    os.makedirs(settings.DOWNLOAD_DIR, exist_ok=True)

    with tempfile.TemporaryDirectory(dir=settings.DOWNLOAD_DIR) as tmpdir:
        output_template = os.path.join(tmpdir, "%(id)s.%(ext)s")

        cmd = [
            "yt-dlp",
            "--no-playlist",
            "--format", "bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best",
            "--merge-output-format", "mp4",
            "--output", output_template,
            "--no-warnings",
            "--quiet",
            "--max-filesize", f"{settings.MAX_FILE_SIZE_MB}m",
            "--socket-timeout", "30",
            "--retries", "3",
            url,
        ]

        try:
            proc = await asyncio.create_subprocess_exec(
                *cmd,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
            )
            stdout, stderr = await asyncio.wait_for(proc.communicate(), timeout=120)

            if proc.returncode != 0:
                err = stderr.decode().strip()
                logger.error(f"yt-dlp xətası: {err}")
                return None, _parse_error(err)

            # Find downloaded file
            for fname in os.listdir(tmpdir):
                if fname.endswith(".mp4"):
                    final_path = os.path.join(settings.DOWNLOAD_DIR, fname)
                    os.rename(os.path.join(tmpdir, fname), final_path)
                    return final_path, None

            return None, "Video faylı tapılmadı"

        except asyncio.TimeoutError:
            logger.error(f"Video yükləmə vaxt aşımı: {url}")
            return None, "Vaxt aşımı: Video çox uzundur və ya server cavab vermir"
        except FileNotFoundError:
            return None, "yt-dlp quraşdırılmayıb. Zəhmət olmasa server administratoru ilə əlaqə saxlayın."
        except Exception as e:
            logger.exception(f"Gözlənilməz xəta: {e}")
            return None, f"Gözlənilməz xəta baş verdi"


def _parse_error(stderr: str) -> str:
    if "Video unavailable" in stderr or "not available" in stderr.lower():
        return "Bu video mövcud deyil və ya silinib"
    elif "Private video" in stderr:
        return "Bu video şəxsidir və əlçatan deyil"
    elif "Sign in" in stderr or "login" in stderr.lower():
        return "Bu video giriş tələb edir"
    elif "copyright" in stderr.lower():
        return "Bu video müəllif hüquqları səbəbindən mövcud deyil"
    elif "File is larger" in stderr or "maxfilesize" in stderr.lower():
        return f"Video faylı çox böyükdür (maksimum {settings.MAX_FILE_SIZE_MB}MB)"
    elif "HTTP Error 404" in stderr:
        return "Video tapılmadı (404)"
    elif "HTTP Error 403" in stderr:
        return "Video əlçatan deyil (403)"
    elif "Connection" in stderr or "network" in stderr.lower():
        return "Şəbəkə xətası baş verdi"
    return "Video yüklənə bilmədi. Linki yoxlayın."

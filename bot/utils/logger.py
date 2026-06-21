import logging
import logging.handlers
import os
from config import settings


def setup_logging():
    os.makedirs(settings.LOG_DIR, exist_ok=True)

    log_format = "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s"
    date_format = "%Y-%m-%d %H:%M:%S"

    root_logger = logging.getLogger()
    root_logger.setLevel(getattr(logging, settings.LOG_LEVEL.upper(), logging.INFO))

    # Console handler
    console_handler = logging.StreamHandler()
    console_handler.setFormatter(logging.Formatter(log_format, date_format))
    root_logger.addHandler(console_handler)

    # Main app log
    app_handler = logging.handlers.TimedRotatingFileHandler(
        os.path.join(settings.LOG_DIR, "app.log"),
        when="midnight", backupCount=30, encoding="utf-8"
    )
    app_handler.setFormatter(logging.Formatter(log_format, date_format))
    root_logger.addHandler(app_handler)

    # Error log
    error_handler = logging.handlers.TimedRotatingFileHandler(
        os.path.join(settings.LOG_DIR, "errors.log"),
        when="midnight", backupCount=30, encoding="utf-8"
    )
    error_handler.setLevel(logging.ERROR)
    error_handler.setFormatter(logging.Formatter(log_format, date_format))
    root_logger.addHandler(error_handler)

    # Download activity log
    download_logger = logging.getLogger("downloads")
    download_handler = logging.handlers.TimedRotatingFileHandler(
        os.path.join(settings.LOG_DIR, "downloads.log"),
        when="midnight", backupCount=30, encoding="utf-8"
    )
    download_handler.setFormatter(logging.Formatter(log_format, date_format))
    download_logger.addHandler(download_handler)
    download_logger.propagate = True

    # User activity log
    activity_logger = logging.getLogger("activity")
    activity_handler = logging.handlers.TimedRotatingFileHandler(
        os.path.join(settings.LOG_DIR, "activity.log"),
        when="midnight", backupCount=30, encoding="utf-8"
    )
    activity_handler.setFormatter(logging.Formatter(log_format, date_format))
    activity_logger.addHandler(activity_handler)
    activity_logger.propagate = True

    # Suppress noisy libs
    logging.getLogger("aiogram").setLevel(logging.WARNING)
    logging.getLogger("aiohttp").setLevel(logging.WARNING)
    logging.getLogger("sqlalchemy.engine").setLevel(logging.WARNING)

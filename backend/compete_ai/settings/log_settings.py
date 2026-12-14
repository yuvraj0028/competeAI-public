import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent.parent

DEBUG = os.environ.get("DJANGO_DEBUG", "True").lower() in ("true", "1", "yes")

LOG_DIR = BASE_DIR / "logs"
LOG_DIR.mkdir(exist_ok=True)

LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "filters": {
        "org_context": {
            "()": "auth_service.logger.OrgContextFilter",
        },
    },
    "formatters": {
        "json": {
            "()": "pythonjsonlogger.json.JsonFormatter",
            "format": "%(asctime)s %(name)s %(levelname)s %(message)s",
        },
        "verbose": {
            "format": "{asctime} [{levelname}] {name}: {message}",
            "style": "{",
        },
    },
    "handlers": {
        "console": {
            "class": "logging.StreamHandler",
            "formatter": "verbose" if DEBUG else "json",
            "filters": ["org_context"],
        },
        "file": {
            "class": "logging.handlers.RotatingFileHandler",
            "filename": str(LOG_DIR / "competeai.log"),
            "maxBytes": 50_000_000,  # 50 MB
            "backupCount": 10,
            "formatter": "json",
            "filters": ["org_context"],
        },
    },
    "loggers": {
        "auth_service": {
            "level": "INFO",
            "handlers": ["console", "file"],
            "propagate": False,
        },
        "django": {
            "level": "WARNING",
            "handlers": ["console", "file"],
            "propagate": False,
        },
        "django.request": {
            "level": "ERROR",
            "handlers": ["console", "file"],
            "propagate": False,
        },
    },
    "root": {
        "level": "INFO",
        "handlers": ["console"],
    },
}

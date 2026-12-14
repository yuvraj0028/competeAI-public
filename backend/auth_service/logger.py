import logging
import uuid
import contextvars
from typing import Optional

from pythonjsonlogger.json import JsonFormatter

# Context variables for structured logging
ctx_org_id = contextvars.ContextVar("org_id", default=None)
ctx_user_id = contextvars.ContextVar("user_id", default=None)
ctx_request_id = contextvars.ContextVar("request_id", default=None)


class OrgContextFilter(logging.Filter):
    """
    Logging filter that injects organization and request context
    into every log record. Pulls from contextvars if available.
    """

    def filter(self, record: logging.LogRecord) -> bool:
        # Priority: extra argument > context variable > None
        record.org_id = getattr(record, "org_id", ctx_org_id.get())
        record.user_id = getattr(record, "user_id", ctx_user_id.get())
        record.request_id = getattr(record, "request_id", ctx_request_id.get())
        return True


def set_logging_context(org_id=None, user_id=None, request_id=None):
    """Set the context for the current thread/task."""
    if org_id: ctx_org_id.set(org_id)
    if user_id: ctx_user_id.set(user_id)
    if request_id: ctx_request_id.set(request_id)


def get_logger(name: str) -> logging.Logger:
    """
    Factory function to get a structured JSON logger.
    """
    logger = logging.getLogger(name)
    if not logger.handlers:
        handler = logging.StreamHandler()
        formatter = JsonFormatter(
            fmt="%(asctime)s %(name)s %(levelname)s %(message)s",
            rename_fields={
                "asctime": "timestamp",
                "name": "logger",
                "levelname": "level",
            },
        )
        handler.setFormatter(formatter)
        logger.addHandler(handler)
        logger.addFilter(OrgContextFilter())
        logger.setLevel(logging.INFO)
    return logger


def generate_request_id() -> str:
    """Generate a unique request ID for tracing."""
    return uuid.uuid4().hex[:16]

import contextvars
import logging
import logging.config
import re
from typing import Any

from celery.exceptions import SoftTimeLimitExceeded, TimeLimitExceeded
from pythonjsonlogger import jsonlogger
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response

from src.config import get_settings

_UVICORN_LOGGERS = ("uvicorn", "uvicorn.error", "uvicorn.access")
_LOG_FMT = (
    "%(levelname)s %(asctime)s %(name)s %(process)d %(processName)s %(message)s"
)
_ACCESS_STATUS_RE = re.compile(r"\s(\d{3})\s*$")

_context: contextvars.ContextVar[dict[str, Any]] = contextvars.ContextVar(
    "log_context", default={}
)


def resolve_level(name: str) -> int:
    return getattr(logging, name.upper(), logging.INFO)


def bind(**fields: Any) -> None:
    current = _context.get().copy()
    for key, value in fields.items():
        if value is not None:
            current[key] = value
    _context.set(current)


def clear_context() -> None:
    _context.set({})


class LogContextMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next) -> Response:
        try:
            return await call_next(request)
        finally:
            clear_context()


class DropSuccessfulAccessLogFilter(logging.Filter):
    def filter(self, record: logging.LogRecord) -> bool:
        if record.name != "uvicorn.access":
            return True
        match = _ACCESS_STATUS_RE.search(record.getMessage())
        if not match:
            return True
        return int(match.group(1)) >= 400


# The API's exception handler already logs the error; Starlette then re-raises it and uvicorn would log it again.
class DropUvicornExceptionLogFilter(logging.Filter):
    def filter(self, record: logging.LogRecord) -> bool:
        return not (record.name == "uvicorn.error" and str(record.msg).startswith("Exception in ASGI application"))


# AnalysisTask.on_failure logs each timeout once, as a warning with the job context; Celery would repeat it as errors.
class DropCeleryTimeLimitLogFilter(logging.Filter):
    def filter(self, record: logging.LogRecord) -> bool:
        if record.name not in ("celery.worker.request", "celery.app.trace"):
            return True
        exc = record.exc_info[1] if record.exc_info else None
        return not (
            isinstance(exc, (SoftTimeLimitExceeded, TimeLimitExceeded))
            or str(record.msg).startswith(("Hard time limit", "Soft time limit"))
        )


class AppJsonFormatter(jsonlogger.JsonFormatter):
    def add_fields(
        self,
        log_record: dict[str, Any],
        record: logging.LogRecord,
        message_dict: dict[str, Any],
    ) -> None:
        super().add_fields(log_record, record, message_dict)
        for key, value in _context.get().items():
            if value is not None:
                log_record[key] = value


def log_config_dict() -> dict[str, Any]:
    level = get_settings().log_level.upper()
    uvicorn_loggers = {
        name: {"level": level, "handlers": [], "propagate": True}
        for name in _UVICORN_LOGGERS
    }
    return {
        "version": 1,
        "disable_existing_loggers": False,
        "formatters": {
            "json": {
                "()": "src.app_logging.AppJsonFormatter",
                "fmt": _LOG_FMT,
            },
        },
        "filters": {
            "drop_successful_access": {
                "()": "src.app_logging.DropSuccessfulAccessLogFilter",
            },
            "drop_uvicorn_exception": {
                "()": "src.app_logging.DropUvicornExceptionLogFilter",
            },
            "drop_celery_time_limit": {
                "()": "src.app_logging.DropCeleryTimeLimitLogFilter",
            },
        },
        "handlers": {
            "console": {
                "class": "logging.StreamHandler",
                "formatter": "json",
                "stream": "ext://sys.stdout",
                "filters": ["drop_successful_access", "drop_uvicorn_exception", "drop_celery_time_limit"],
            },
        },
        "root": {
            "level": level,
            "handlers": ["console"],
        },
        "loggers": uvicorn_loggers,
    }


def configure() -> None:
    logging.config.dictConfig(log_config_dict())

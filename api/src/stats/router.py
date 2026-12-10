import asyncio
import logging

from fastapi import APIRouter

from src.codes import SystemCode
from src.db.stats import find_public_stats
from src.exceptions import AppError
from src.schemas import PublicStatsResponse

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/stats", tags=["stats"])

_REFRESH_SECONDS = 300
_stats: dict | None = None


async def refresh_stats_periodically() -> None:
    global _stats
    while True:
        try:
            _stats = await find_public_stats()
        except Exception:
            logger.exception("usage statistics refresh failed")
        await asyncio.sleep(_REFRESH_SECONDS)


@router.get(
    "",
    response_model=PublicStatsResponse,
    description="Usage statistics of completed analyses, refreshed every five minutes.",
)
async def get_stats() -> dict:
    if _stats is None:
        raise AppError(SystemCode.SYSTEM_INTERNAL_SERVER_ERROR)
    return _stats

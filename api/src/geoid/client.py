import asyncio
import uuid

import httpx

from src.codes import SystemCode
from src.config import Settings
from src.exceptions import AppError

_RETRY_DELAY_S = 0.5
_MAX_ATTEMPTS = 2
_BATCH_SIZE = 1000


def _is_retryable(status: int) -> bool:
    return status >= 500 or status in (408, 429)


def _check_geo_id(geo_id: str) -> str:
    try:
        return str(uuid.UUID(geo_id))
    except ValueError:
        raise AppError(SystemCode.VALIDATION_INVALID_GEO_ID, args=[geo_id])


async def _request(client: httpx.AsyncClient, url: str, geo_ids: list[str], token: str | None = None) -> list[dict]:
    cause: str | None = None
    headers = {"Accept": "application/geo+json, application/json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    for attempt in range(_MAX_ATTEMPTS):
        if attempt > 0:
            await asyncio.sleep(_RETRY_DELAY_S)
        try:
            resp = await client.post(url, json={"geoids": geo_ids}, headers=headers)
        except Exception as e:
            cause = str(e)
            continue
        if resp.status_code == 200:
            return resp.json()["features"]
        cause = f"{resp.status_code} {resp.text}"
        if not _is_retryable(resp.status_code):
            break
    raise AppError(SystemCode.SERVICE_GEOID_UNAVAILABLE, cause=f"Operation failed: {cause}")


async def resolve_geo_ids(geo_ids: list[str], settings: Settings, token: str | None = None) -> list[dict | None]:
    if not settings.geoid_base_url:
        raise AppError(SystemCode.SERVICE_GEOID_NOT_CONFIGURED)

    url = f"{settings.geoid_base_url.rstrip('/')}/bulk_resolve"
    ids = [_check_geo_id(geo_id) for geo_id in geo_ids]
    found: dict[str, dict] = {}
    sem = asyncio.Semaphore(settings.geoid_resolve_concurrency)

    async with httpx.AsyncClient(timeout=30) as client:
        async def _resolve_batch(batch: list[str]):
            async with sem:
                features = await _request(client, url, batch, token)
            found.update({f["id"]: f for f in features if f.get("geometry")})

        await asyncio.gather(*[_resolve_batch(ids[i:i + _BATCH_SIZE]) for i in range(0, len(ids), _BATCH_SIZE)])

    return [
        {**f, "properties": {**(f.get("properties") or {}), "geoid": geo_id}} if (f := found.get(key)) else None
        for geo_id, key in zip(geo_ids, ids)
    ]

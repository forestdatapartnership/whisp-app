import asyncio
import uuid

import httpx

from src.codes import SystemCode
from src.config import Settings
from src.exceptions import AppError

_RETRY_DELAY_S = 0.5
_MAX_ATTEMPTS = 2
# GeoID defaults to 1,000 IDs; a 413 response triggers smaller batches.
_BATCH_SIZE = 1000


def _is_retryable(status: int) -> bool:
    return status >= 500 or status in (408, 429)


def _check_geo_id(geo_id: str) -> str:
    try:
        return str(uuid.UUID(geo_id))
    except ValueError:
        raise AppError(SystemCode.VALIDATION_INVALID_GEO_ID, args=[geo_id])


def _unavailable(cause: str) -> AppError:
    return AppError(SystemCode.SERVICE_GEOID_UNAVAILABLE, cause=f"Operation failed: {cause}")


async def _request_batch(
    client: httpx.AsyncClient, url: str, geo_ids: list[str],
    semaphore: asyncio.Semaphore, token: str | None,
) -> dict[str, dict | None]:
    headers = {"Accept": "application/geo+json, application/json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    cause = "no response"
    for attempt in range(_MAX_ATTEMPTS):
        if attempt:
            await asyncio.sleep(_RETRY_DELAY_S)
        try:
            async with semaphore:
                resp = await client.post(url, json={"geoids": geo_ids}, headers=headers)
        except httpx.RequestError as exc:
            cause = str(exc)
            continue
        if resp.status_code == 413 and len(geo_ids) > 1:
            midpoint = len(geo_ids) // 2
            left = await _request_batch(client, url, geo_ids[:midpoint], semaphore, token)
            right = await _request_batch(client, url, geo_ids[midpoint:], semaphore, token)
            return {**left, **right}
        if resp.status_code == 200:
            try:
                data = resp.json()
                if not isinstance(data, dict) or data.get("type") != "FeatureCollection":
                    raise ValueError("expected a FeatureCollection")
                features, missing = data.get("features"), data.get("not_found")
                if not isinstance(features, list) or not isinstance(missing, list):
                    raise ValueError("expected features and not_found lists")
                expected = set(geo_ids)
                resolved: dict[str, dict | None] = {}
                for item in features:
                    if not isinstance(item, dict) or item.get("type") != "Feature":
                        raise ValueError("invalid feature")
                    if not isinstance(item.get("id"), str) or not isinstance(item.get("properties"), (dict, type(None))):
                        raise ValueError("invalid feature id or properties")
                    key = str(uuid.UUID(item["id"]))
                    if key in resolved or key not in expected:
                        raise ValueError("unexpected or duplicate GeoID")
                    resolved[key] = item if item.get("geometry") else None
                for item in missing:
                    if not isinstance(item, str):
                        raise ValueError("invalid missing GeoID")
                    key = str(uuid.UUID(item))
                    if key in resolved or key not in expected:
                        raise ValueError("unexpected or duplicate GeoID")
                    resolved[key] = None
                if set(resolved) != expected:
                    raise ValueError("incomplete GeoID response")
                return resolved
            except (ValueError, TypeError, KeyError) as exc:
                raise _unavailable(f"invalid bulk response: {exc}") from exc
        cause = f"{resp.status_code} {resp.text}"
        if not _is_retryable(resp.status_code):
            break
    raise _unavailable(cause)


async def resolve_geo_ids(geo_ids: list[str], settings: Settings, token: str | None = None) -> list[dict | None]:
    if not settings.geoid_base_url:
        raise AppError(SystemCode.SERVICE_GEOID_NOT_CONFIGURED)

    normalized = [_check_geo_id(geo_id) for geo_id in geo_ids]
    unique_ids = list(dict.fromkeys(normalized))
    if not unique_ids:
        return []

    url = f"{settings.geoid_base_url.rstrip('/')}/bulk_resolve"
    semaphore = asyncio.Semaphore(settings.geoid_resolve_concurrency)
    batches = [unique_ids[i:i + _BATCH_SIZE] for i in range(0, len(unique_ids), _BATCH_SIZE)]
    async with httpx.AsyncClient(timeout=30) as client:
        responses = await asyncio.gather(*[
            _request_batch(client, url, batch, semaphore, token) for batch in batches
        ])

    resolved = {key: value for batch in responses for key, value in batch.items()}
    results = []
    for original, key in zip(geo_ids, normalized):
        feature = resolved[key]
        if feature is None:
            results.append(None)
        else:
            results.append({**feature, "properties": {**(feature.get("properties") or {}), "geoid": original}})
    return results

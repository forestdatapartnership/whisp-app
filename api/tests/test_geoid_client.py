import asyncio
import inspect
import json
import unittest
import uuid
from types import SimpleNamespace
from unittest.mock import AsyncMock, patch

import httpx

from src.codes import SystemCode
from src.exceptions import AppError
from src.geoid import client as geoid


def make_id(number):
    return str(uuid.UUID(int=number))


def feature(geo_id):
    return {"type": "Feature", "id": geo_id, "geometry": {"type": "Point", "coordinates": [0, 0]}, "properties": {"uri": "example"}}


class BulkResolutionTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.calls = []
        self.settings = SimpleNamespace(geoid_base_url="https://geoid.test/", geoid_resolve_concurrency=3)
        self.real_client = httpx.AsyncClient
        self.handler = self.success

    def success(self, request, ids):
        return httpx.Response(200, json={"type": "FeatureCollection", "features": [feature(i) for i in ids], "not_found": []})

    async def resolve(self, ids, token=None):
        async def request_handler(request):
            ids = json.loads(request.content)["geoids"]
            self.calls.append((request, ids))
            response = self.handler(request, ids)
            return await response if inspect.isawaitable(response) else response

        def client_factory(*args, **kwargs):
            return self.real_client(*args, transport=httpx.MockTransport(request_handler), **kwargs)

        with patch.object(geoid.httpx, "AsyncClient", side_effect=client_factory), patch.object(geoid, "_RETRY_DELAY_S", 0):
            return await geoid.resolve_geo_ids(ids, self.settings, token=token)

    async def test_2500_ids_use_three_requests_and_preserve_order(self):
        ids = [make_id(n) for n in range(1, 2501)]
        result = await self.resolve(ids, token="test-token")
        self.assertEqual([len(batch) for _, batch in self.calls], [1000, 1000, 500])
        self.assertEqual([r["properties"]["geoid"] for r in result], ids)
        self.assertTrue(all(r.method == "POST" and r.url.path == "/bulk_resolve" for r, _ in self.calls))
        self.assertTrue(all(r.headers["authorization"] == "Bearer test-token" for r, _ in self.calls))

    async def test_batches_finish_out_of_order_but_results_remain_ordered(self):
        completed = []
        async def response(request, ids):
            if ids[0] == make_id(1):
                await asyncio.sleep(0.02)
            completed.append(ids[0])
            return self.success(request, ids)
        self.handler = response
        with patch.object(geoid, "_BATCH_SIZE", 2):
            ids = [make_id(n) for n in range(1, 7)]
            result = await self.resolve(ids)
        self.assertNotEqual(completed, [make_id(1), make_id(3), make_id(5)])
        self.assertEqual([r["properties"]["geoid"] for r in result], ids)

    async def test_duplicates_noncanonical_ids_and_missing_preserve_positions(self):
        first, missing = make_id(10), make_id(11)
        upper = "ABCDEFAB-CDEF-ABCD-EFAB-CDEFABCDEFAB"
        normalized = str(uuid.UUID(upper))
        ids = [upper, first, missing, upper, missing]
        def response(request, batch):
            self.assertEqual(batch, [normalized, first, missing])
            return httpx.Response(200, json={"type": "FeatureCollection", "features": [feature(first), feature(normalized)], "not_found": [missing]})
        self.handler = response
        result = await self.resolve(ids)
        self.assertEqual([r["properties"]["geoid"] if r else None for r in result], [upper, first, None, upper, None])
        self.assertIsNot(result[0], result[3])

    async def test_invalid_uuid_before_any_request(self):
        with self.assertRaises(AppError) as caught:
            await self.resolve([make_id(1), "invalid"])
        self.assertEqual(caught.exception.code, SystemCode.VALIDATION_INVALID_GEO_ID)
        self.assertEqual(caught.exception.format_args, ["invalid"])
        self.assertEqual(self.calls, [])

    async def test_empty_list_does_not_request(self):
        self.assertEqual(await self.resolve([]), [])
        self.assertEqual(self.calls, [])

    async def test_no_service_configured(self):
        self.settings.geoid_base_url = ""
        with self.assertRaises(AppError) as caught:
            await self.resolve([make_id(1)])
        self.assertEqual(caught.exception.code, SystemCode.SERVICE_GEOID_NOT_CONFIGURED)

    async def test_413_splits_until_under_service_limit(self):
        def response(request, ids):
            return httpx.Response(413) if len(ids) > 2 else self.success(request, ids)
        self.handler = response
        ids = [make_id(n) for n in range(1, 6)]
        result = await self.resolve(ids)
        self.assertEqual([len(batch) for _, batch in self.calls], [5, 2, 3, 1, 2])
        self.assertEqual([r["properties"]["geoid"] for r in result], ids)

    async def test_429_retry_and_500_failure(self):
        self.handler = lambda request, ids: httpx.Response(429) if len(self.calls) == 1 else self.success(request, ids)
        self.assertEqual(len(await self.resolve([make_id(1)])), 1)
        self.assertEqual(len(self.calls), 2)
        self.calls.clear()
        self.handler = lambda request, ids: httpx.Response(500)
        with self.assertRaises(AppError) as caught:
            await self.resolve([make_id(1)])
        self.assertEqual(caught.exception.code, SystemCode.SERVICE_GEOID_UNAVAILABLE)
        self.assertEqual(len(self.calls), 2)

    async def test_413_for_single_id_reports_service_error(self):
        self.handler = lambda request, ids: httpx.Response(413)
        with self.assertRaises(AppError) as caught:
            await self.resolve([make_id(1)])
        self.assertEqual(caught.exception.code, SystemCode.SERVICE_GEOID_UNAVAILABLE)
        self.assertEqual(len(self.calls), 1)

    async def test_missing_bulk_endpoint_is_service_error(self):
        self.handler = lambda request, ids: httpx.Response(404)
        with self.assertRaises(AppError) as caught:
            await self.resolve([make_id(1)])
        self.assertEqual(caught.exception.code, SystemCode.SERVICE_GEOID_UNAVAILABLE)
        self.assertEqual(len(self.calls), 1)

    async def test_network_error_retries(self):
        def response(request, ids):
            if len(self.calls) == 1:
                raise httpx.ConnectError("offline", request=request)
            return self.success(request, ids)
        self.handler = response
        self.assertEqual(len(await self.resolve([make_id(1)])), 1)
        self.assertEqual(len(self.calls), 2)

    async def test_bad_bulk_responses_are_service_errors(self):
        responses = [
            {"type": "FeatureCollection", "features": [], "not_found": []},
            {"type": "FeatureCollection", "features": [feature(make_id(2))], "not_found": []},
            {"type": "FeatureCollection", "features": [feature(make_id(1))], "not_found": [make_id(1)]},
            {"type": "FeatureCollection", "features": "wrong", "not_found": []},
            {"type": "Feature", "features": [], "not_found": []},
            {"type": "FeatureCollection", "features": [], "not_found": [123]},
            {"type": "FeatureCollection", "features": [{**feature(make_id(1)), "id": 123}], "not_found": []},
            {"type": "FeatureCollection", "features": [{**feature(make_id(1)), "properties": "invalid"}], "not_found": []},
        ]
        for body in responses:
            with self.subTest(body=body):
                self.handler = lambda request, ids, body=body: httpx.Response(200, json=body)
                with self.assertRaises(AppError) as caught:
                    await self.resolve([make_id(1)])
                self.assertEqual(caught.exception.code, SystemCode.SERVICE_GEOID_UNAVAILABLE)

    async def test_missing_geometry_remains_not_found(self):
        def response(request, ids):
            item = feature(ids[0])
            item["geometry"] = None
            return httpx.Response(200, json={"type": "FeatureCollection", "features": [item], "not_found": []})
        self.handler = response
        self.assertEqual(await self.resolve([make_id(1)]), [None])


class SubmitGeoIdsTests(unittest.IsolatedAsyncioTestCase):
    async def test_success_passes_ordered_features_to_submission(self):
        from fastapi import Request
        from src.schemas import SubmitGeoIdsRequest
        from src.submit.router import submit_geo_ids
        from src.submit.schemas import SubmitResult

        first, second = make_id(1), make_id(2)
        settings = SimpleNamespace(geoid_base_url="https://geoid.test", geoid_resolve_concurrency=2,
                                   max_request_body_size_bytes=None)
        request = Request({"type": "http", "method": "POST", "path": "/api/submit/geo-ids", "headers": [],
                           "scheme": "http", "server": ("test", 80)})
        body = SubmitGeoIdsRequest(geoIds=[second, first, second])
        api_key = SimpleNamespace(key_id=1, user_id=2, max_concurrent_analyses=3)
        actual_client = httpx.AsyncClient
        def handler(req):
            return httpx.Response(200, json={"type": "FeatureCollection", "features": [feature(first), feature(second)], "not_found": []})
        def factory(*args, **kwargs):
            return actual_client(*args, transport=httpx.MockTransport(handler), **kwargs)
        with patch.object(geoid.httpx, "AsyncClient", side_effect=factory), \
             patch("src.submit.router.service.validate_feature_collection", return_value={"count": 3}) as validate, \
             patch("src.submit.router.service.new_token", return_value="token"), \
             patch("src.submit.router.service.submit", new_callable=AsyncMock, return_value=SubmitResult(code=SystemCode.ANALYSIS_QUEUED)):
            response = await submit_geo_ids(request, body, settings, api_key, x_geoid_token=None, earth_engine=None)
        self.assertEqual(response.status_code, 202)
        features = validate.call_args.args[0]["features"]
        self.assertEqual([f["properties"]["geoid"] for f in features], [second, first, second])

    async def test_missing_ids_reach_existing_submit_error_in_original_order(self):
        from fastapi import Request
        from src.schemas import SubmitGeoIdsRequest
        from src.submit.router import submit_geo_ids

        first, missing = make_id(1), make_id(2)
        settings = SimpleNamespace(geoid_base_url="https://geoid.test", geoid_resolve_concurrency=2,
                                   max_request_body_size_bytes=None)
        request = Request({"type": "http", "method": "POST", "path": "/api/submit/geo-ids", "headers": []})
        body = SubmitGeoIdsRequest(geoIds=[missing, first, missing])
        actual_client = httpx.AsyncClient

        def handler(req):
            return httpx.Response(200, json={"type": "FeatureCollection", "features": [feature(first)], "not_found": [missing]})

        def factory(*args, **kwargs):
            return actual_client(*args, transport=httpx.MockTransport(handler), **kwargs)

        with patch.object(geoid.httpx, "AsyncClient", side_effect=factory):
            with self.assertRaises(AppError) as caught:
                await submit_geo_ids(request, body, settings, api_key=None, x_geoid_token=None, earth_engine=None)
        self.assertEqual(caught.exception.code, SystemCode.VALIDATION_GEO_ID_NOT_FOUND)
        self.assertEqual(caught.exception.cause, "The following GeoIDs were not found:\n" + missing + "\n" + missing)


if __name__ == "__main__":
    unittest.main()

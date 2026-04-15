from decimal import Decimal

import httpx
import pytest
from fastapi import HTTPException

from app.config import Settings
from app.services import ExchangeRateService


class DummyAsyncClient:
    def __init__(self, response=None, error=None, timeout=None):
        self.response = response
        self.error = error
        self.timeout = timeout

    async def __aenter__(self):
        return self

    async def __aexit__(self, exc_type, exc, tb):
        return None

    async def get(self, url):
        if self.error:
            raise self.error
        return self.response


@pytest.mark.asyncio
async def test_convert_success(monkeypatch):
    response = httpx.Response(
        200,
        json={
            "result": "success",
            "base_code": "USD",
            "target_code": "EUR",
            "conversion_rate": 0.92,
            "conversion_result": 92.0,
            "time_last_update_utc": "Tue, 15 Apr 2026 00:00:01 +0000",
            "time_next_update_utc": "Wed, 16 Apr 2026 00:00:01 +0000",
        },
        request=httpx.Request("GET", "https://example.com"),
    )

    monkeypatch.setattr(
        httpx,
        "AsyncClient",
        lambda timeout: DummyAsyncClient(response=response, timeout=timeout),
    )

    service = ExchangeRateService(Settings())
    service.settings.exchangerate_api_key = "test-key"

    result = await service.convert(Decimal("100"), "USD", "EUR")

    assert result.converted_amount == Decimal("92.0")
    assert result.conversion_rate == Decimal("0.92")


@pytest.mark.asyncio
async def test_convert_provider_error(monkeypatch):
    response = httpx.Response(
        200,
        json={"result": "error", "error-type": "unsupported-code"},
        request=httpx.Request("GET", "https://example.com"),
    )

    monkeypatch.setattr(
        httpx,
        "AsyncClient",
        lambda timeout: DummyAsyncClient(response=response, timeout=timeout),
    )

    service = ExchangeRateService(Settings())
    service.settings.exchangerate_api_key = "test-key"

    with pytest.raises(HTTPException) as exc_info:
        await service.convert(Decimal("100"), "AAA", "EUR")

    assert exc_info.value.status_code == 400
    assert "unsupported-code" in exc_info.value.detail


@pytest.mark.asyncio
async def test_convert_timeout(monkeypatch):
    request = httpx.Request("GET", "https://example.com")
    monkeypatch.setattr(
        httpx,
        "AsyncClient",
        lambda timeout: DummyAsyncClient(
            error=httpx.ReadTimeout("Request timed out", request=request),
            timeout=timeout,
        ),
    )

    service = ExchangeRateService(Settings())
    service.settings.exchangerate_api_key = "test-key"

    with pytest.raises(HTTPException) as exc_info:
        await service.convert(Decimal("100"), "USD", "EUR")

    assert exc_info.value.status_code == 504

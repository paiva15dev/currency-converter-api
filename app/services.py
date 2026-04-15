from decimal import Decimal

import httpx
from fastapi import HTTPException, status

from app.config import Settings
from app.schemas import ConversionResponse


class ExchangeRateService:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings

    async def convert(
        self,
        amount: Decimal,
        from_currency: str,
        to_currency: str,
    ) -> ConversionResponse:
        if not self.settings.exchangerate_api_key:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="EXCHANGERATE_API_KEY is not configured.",
            )

        url = (
            f"{self.settings.exchangerate_api_base_url}/"
            f"{self.settings.exchangerate_api_key}/pair/"
            f"{from_currency}/{to_currency}/{amount}"
        )

        try:
            async with httpx.AsyncClient(timeout=self.settings.request_timeout_seconds) as client:
                response = await client.get(url)
                response.raise_for_status()
        except httpx.TimeoutException as exc:
            raise HTTPException(
                status_code=status.HTTP_504_GATEWAY_TIMEOUT,
                detail="The exchange-rate provider timed out.",
            ) from exc
        except httpx.HTTPStatusError as exc:
            raise HTTPException(
                status_code=status.HTTP_502_BAD_GATEWAY,
                detail="The exchange-rate provider returned an unexpected HTTP status.",
            ) from exc
        except httpx.HTTPError as exc:
            raise HTTPException(
                status_code=status.HTTP_502_BAD_GATEWAY,
                detail="Unable to reach the exchange-rate provider.",
            ) from exc

        payload = response.json()
        if payload.get("result") != "success":
            error_type = payload.get("error-type", "unknown-error")
            status_code = status.HTTP_400_BAD_REQUEST
            if error_type in {"invalid-key", "inactive-account", "quota-reached"}:
                status_code = status.HTTP_502_BAD_GATEWAY
            raise HTTPException(
                status_code=status_code,
                detail=f"Exchange-rate provider error: {error_type}.",
            )

        return ConversionResponse(
            amount=amount,
            from_currency=payload["base_code"],
            to_currency=payload["target_code"],
            conversion_rate=Decimal(str(payload["conversion_rate"])),
            converted_amount=Decimal(str(payload["conversion_result"])),
            time_last_update_utc=payload["time_last_update_utc"],
            time_next_update_utc=payload["time_next_update_utc"],
        )

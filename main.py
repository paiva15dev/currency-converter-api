from decimal import Decimal

from fastapi import FastAPI, Query

from app.config import get_settings
from app.schemas import ConversionResponse, ErrorResponse, HealthResponse
from app.services import ExchangeRateService

app = FastAPI(
    title="Currency Converter API",
    description="Convert amounts between currencies using live exchange rates.",
    version="1.0.0",
)


@app.get("/health", response_model=HealthResponse)
async def healthcheck() -> HealthResponse:
    return HealthResponse(status="ok")


@app.get(
    "/convert",
    response_model=ConversionResponse,
    responses={
        400: {"model": ErrorResponse},
        500: {"model": ErrorResponse},
        502: {"model": ErrorResponse},
        504: {"model": ErrorResponse},
    },
)
async def convert_currency(
    amount: Decimal = Query(..., gt=0, description="Amount to convert."),
    from_currency: str = Query(..., min_length=3, max_length=3, alias="from"),
    to_currency: str = Query(..., min_length=3, max_length=3, alias="to"),
) -> ConversionResponse:
    service = ExchangeRateService(get_settings())
    return await service.convert(
        amount=amount,
        from_currency=from_currency.upper(),
        to_currency=to_currency.upper(),
    )

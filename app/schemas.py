from decimal import Decimal

from pydantic import BaseModel, Field


class ConversionResponse(BaseModel):
    amount: Decimal = Field(..., description="Original amount to convert.")
    from_currency: str = Field(..., min_length=3, max_length=3)
    to_currency: str = Field(..., min_length=3, max_length=3)
    conversion_rate: Decimal = Field(..., description="Rate from base to target currency.")
    converted_amount: Decimal = Field(..., description="Converted amount.")
    time_last_update_utc: str
    time_next_update_utc: str


class HealthResponse(BaseModel):
    status: str


class ErrorResponse(BaseModel):
    detail: str

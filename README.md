# Currency Converter API

A Python FastAPI service that converts amounts between currencies using live exchange rates from [ExchangeRate-API](https://www.exchangerate-api.com/docs/overview).

## Features

- `GET /convert` endpoint for live currency conversion
- `GET /health` endpoint for simple uptime checks
- Environment-variable configuration for API credentials and timeout
- Tests that mock the upstream exchange-rate provider

## Setup

1. Create and activate a virtual environment.
2. Install dependencies:

```bash
py -m pip install -r requirements.txt
```

3. Copy `.env.example` values into your environment and set `EXCHANGERATE_API_KEY`.

## Run

```bash
py -m uvicorn main:app --reload
```

The API will start at `http://127.0.0.1:8000`.

## Example Request

```bash
curl "http://127.0.0.1:8000/convert?amount=100&from=USD&to=BRL"
```

Example response:

```json
{
  "amount": 100,
  "from_currency": "USD",
  "to_currency": "BRL",
  "conversion_rate": 5.23,
  "converted_amount": 523,
  "time_last_update_utc": "Tue, 15 Apr 2026 00:00:01 +0000",
  "time_next_update_utc": "Wed, 16 Apr 2026 00:00:01 +0000"
}
```

## Testing

```bash
py -m pytest
```

## ExchangeRate-API Notes

- Pair endpoint format: `GET https://v6.exchangerate-api.com/v6/YOUR-API-KEY/pair/USD/EUR/100`
- Docs used:
  - [Overview](https://www.exchangerate-api.com/docs/overview)
  - [Pair conversion endpoint](https://www.exchangerate-api.com/docs/pair-conversion-requests)

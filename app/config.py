from functools import lru_cache
import os


class Settings:
    def __init__(self) -> None:
        self.exchangerate_api_key = os.getenv("EXCHANGERATE_API_KEY", "").strip()
        self.exchangerate_api_base_url = os.getenv(
            "EXCHANGERATE_API_BASE_URL",
            "https://v6.exchangerate-api.com/v6",
        ).rstrip("/")
        self.request_timeout_seconds = float(
            os.getenv("EXCHANGERATE_API_TIMEOUT_SECONDS", "10")
        )


@lru_cache
def get_settings() -> Settings:
    return Settings()

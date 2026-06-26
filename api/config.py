import os
from functools import lru_cache
from typing import Optional


class Settings:
    """Small environment-backed settings object.

    This avoids exposing secrets to the frontend. The GitHub token is only read
    by the API process and is never returned by any endpoint.
    """

    def __init__(self) -> None:
        self.github_token: Optional[str] = os.getenv("GITHUB_TOKEN")
        self.github_owner: Optional[str] = os.getenv("GITHUB_OWNER")
        self.github_repo: Optional[str] = os.getenv("GITHUB_REPO")
        self.github_org: Optional[str] = os.getenv("GITHUB_ORG")
        self.github_base_branch: str = os.getenv("GITHUB_BASE_BRANCH", "main")
        self.github_api_url: str = os.getenv("GITHUB_API_URL", "https://api.github.com")
        self.allowed_origins: list[str] = [
            origin.strip()
            for origin in os.getenv(
                "ALLOWED_ORIGINS",
                "http://localhost:3000,http://127.0.0.1:3000",
            ).split(",")
            if origin.strip()
        ]
        self.cache_ttl_seconds: int = int(os.getenv("CACHE_TTL_SECONDS", "60"))


@lru_cache
def get_settings() -> Settings:
    return Settings()

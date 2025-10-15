from __future__ import annotations

import os
from functools import lru_cache
from zoneinfo import ZoneInfo

from pydantic import BaseModel, Field


class Settings(BaseModel):
    DEBUG: bool = Field(default=False)
    TIMEZONE: ZoneInfo = Field(default=ZoneInfo(os.getenv("TIMEZONE", "America/New_York")))

    DATABASE_URL: str = Field(default=os.getenv("DATABASE_URL", "sqlite:///./aethelred.db"))
    REDIS_URL: str = Field(default=os.getenv("REDIS_URL", "redis://localhost:6379/0"))

    OPENAI_API_KEY: str | None = Field(default=os.getenv("OPENAI_API_KEY"))
    FRED_API_KEY: str | None = Field(default=os.getenv("FRED_API_KEY"))
    NEWS_API_KEY: str | None = Field(default=os.getenv("NEWS_API_KEY"))
    SEC_USER_AGENT: str | None = Field(default=os.getenv("SEC_USER_AGENT"))

    LLM_DISABLED: bool = Field(default=os.getenv("LLM_DISABLED", "true").lower() in {"1", "true", "yes"})


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()


settings = get_settings()

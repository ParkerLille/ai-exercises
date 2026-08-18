from functools import lru_cache
from typing import Literal

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    llm_base_url: str = "https://api.openai.com/v1"
    llm_api_key: str = ""
    llm_quiz_model: str = ""
    llm_report_model: str = ""
    llm_structured_output_method: Literal[
        "json_schema", "function_calling", "json_mode"
    ] = "json_schema"
    llm_timeout_seconds: float = Field(default=30.0, gt=0)
    llm_max_retries: int = Field(default=2, ge=0)
    sensitive_words: str = ""


@lru_cache
def get_settings() -> Settings:
    return Settings()

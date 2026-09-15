from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    sensitive_words: str = ""
    wechat_app_id: str = ""
    wechat_app_secret: str = ""
    wechat_code2session_url: str = "https://api.weixin.qq.com/sns/jscode2session"
    auth_token_ttl_seconds: int = 2_592_000
    database_url: str = ""
    learning_storage: str = "mysql"


@lru_cache
def get_settings() -> Settings:
    return Settings()

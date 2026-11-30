from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class _AppSettings(BaseSettings):
    database_url: str
    aws_region: str
    aws_access_key_id: str | None = None
    aws_secret_access_key: str | None = None
    sqs_endpoint_url: str | None = None
    sqs_queue_url: str
    jwt_secret_key: str
    jwt_algorithm: str
    jwt_access_token_expire_minutes: int

    model_config = SettingsConfigDict(
        env_file=".env", env_file_encoding="utf-8", extra="ignore"
    )


@lru_cache
def get_app_settings() -> _AppSettings:
    return _AppSettings()

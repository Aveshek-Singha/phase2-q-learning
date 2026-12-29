import re
from pathlib import Path

from pydantic import Field, PositiveFloat, SecretStr, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

from app.config import constants as limits
from app.config.defaults import (
    DEFAULTS,
    MAX_ATTEMPTS,
    ORIGIN_PATTERN,
    TABLE_PATTERN,
    LogLevel,
)


def is_malformed(key: str) -> bool:
    return re.fullmatch(r"[a-zA-Z0-9_-]+", key) is None


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env", frozen=True, hide_input_in_errors=True
    )
    api_keys: SecretStr
    extension_origin: str = Field(
        default=DEFAULTS.extension_origin, pattern=ORIGIN_PATTERN
    )
    database_path: Path = DEFAULTS.database_path
    supabase_url: str = Field(pattern=r"^https://[a-z0-9]+\.supabase\.co$")
    supabase_secret_key: SecretStr
    supabase_table: str = Field(DEFAULTS.supabase_table, pattern=TABLE_PATTERN)
    retry_base_seconds: PositiveFloat = DEFAULTS.retry_base_seconds
    retry_max_delay_seconds: PositiveFloat = DEFAULTS.retry_max_delay_seconds
    retry_max_attempts: int = Field(
        DEFAULTS.retry_max_attempts, ge=1, le=MAX_ATTEMPTS
    )
    worker_poll_seconds: PositiveFloat = DEFAULTS.worker_poll_seconds
    log_level: LogLevel = DEFAULTS.log_level

    @field_validator("api_keys")
    @classmethod
    def validate_keys(cls, value: SecretStr) -> SecretStr:
        keys = value.get_secret_value().split(",")
        if min(map(len, keys)) < limits.MIN_KEY_LENGTH:
            raise ValueError("Generate a key with secrets.token_urlsafe(32)")
        if any(is_malformed(key) for key in keys):
            raise ValueError("Use URL-safe keys")
        return value

    @field_validator("supabase_secret_key")
    @classmethod
    def validate_secret(cls, value: SecretStr) -> SecretStr:
        key = value.get_secret_value()
        if is_malformed(key):
            raise ValueError("Use a URL-safe Supabase key")
        if len(key) < limits.MIN_KEY_LENGTH:
            raise ValueError("Set a Supabase secret")
        return value

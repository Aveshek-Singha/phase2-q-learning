from pathlib import Path
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, PositiveFloat

CONFIG_PATH = Path(__file__).resolve().parents[2] / "config.json"
ORIGIN_PATTERN = r"^chrome-extension://[a-p]{32}$"
TABLE_PATTERN = r"^[a-z_]+$"
MAX_ATTEMPTS = 100
LogLevel = Literal["INFO", "WARNING", "ERROR"]


class LocalDefaults(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    extension_origin: str = Field(pattern=ORIGIN_PATTERN)
    database_path: Path
    supabase_table: str = Field(pattern=TABLE_PATTERN)
    retry_base_seconds: PositiveFloat
    retry_max_delay_seconds: PositiveFloat
    retry_max_attempts: int = Field(ge=1, le=MAX_ATTEMPTS)
    worker_poll_seconds: PositiveFloat
    log_level: LogLevel


DEFAULTS = LocalDefaults.model_validate_json(CONFIG_PATH.read_bytes())

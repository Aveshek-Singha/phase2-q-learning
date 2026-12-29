from pathlib import Path

import pytest
from pydantic import ValidationError

from app.config.defaults import CONFIG_PATH, LocalDefaults
from tests.conftest import build_settings


def test_defaults_and_override(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    defaults = LocalDefaults.model_validate_json(CONFIG_PATH.read_bytes())
    assert defaults.retry_max_attempts == 10
    monkeypatch.setenv("RETRY_MAX_ATTEMPTS", "4")
    settings = build_settings(tmp_path)
    assert settings.retry_max_attempts == 4


def test_json_rejects_credential() -> None:
    defaults = LocalDefaults.model_validate_json(CONFIG_PATH.read_bytes())
    with pytest.raises(ValidationError):
        LocalDefaults.model_validate(
            {**defaults.model_dump(), "supabase_secret_key": "fixture"}
        )

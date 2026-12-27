"""Check that wrong settings are refused with a clear reason."""
import json
from logging import ERROR
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from configuration import SETTINGS, load_settings
from rules import CONFIG
from settings import ConfigurationError, Json
from tests.scenes import REWARDS


def load_text(text: str) -> None:
    with TemporaryDirectory() as folder:
        path = Path(folder) / CONFIG.name
        path.write_text(text, encoding="utf8")
        load_settings(path)


def copy_sections() -> dict[str, dict[str, Json]]:
    return {key: part._asdict() for key, part in SETTINGS._asdict().items()}


def load_changed(name: str, value: Json) -> None:
    """Load the saved settings with one changed field."""
    root = copy_sections()
    changes = {
        key: part | {name: value} for key, part in root.items() if name in part
    }
    load_text(json.dumps(root | changes))


class Reading(TestCase):
    def assert_logged(self, text: str) -> None:
        with self.assertLogs("configuration", level=ERROR):
            with self.assertRaisesRegex(ConfigurationError, "Invalid JSON"):
                load_text(text)

    def test_saved_settings(self) -> None:
        self.assertEqual(SETTINGS.rewards, REWARDS)

    def test_broken_json_is_logged(self) -> None:
        for text in ("", '{"rewards":', "[" * 50_000):
            self.assert_logged(text)

    def test_repeated_key_is_logged(self) -> None:
        self.assert_logged('{"rewards": {}, "rewards": {}}')

    def test_missing_file_is_logged(self) -> None:
        with self.assertLogs("configuration", level=ERROR):
            with self.assertRaises(ConfigurationError):
                load_settings(CONFIG.with_name("missing.json"))

    def test_wrong_structure(self) -> None:
        numbers = json.dumps(dict.fromkeys(SETTINGS._fields, 1))
        for text in ("null", "[]", "{}", '{"rewards": 1}', numbers):
            with self.assertRaisesRegex(ConfigurationError, "Expected"):
                load_text(text)

    def test_unknown_field(self) -> None:
        root = copy_sections()
        root["rewards"]["bonus"] = 1
        text = json.dumps(root)
        with self.assertRaisesRegex(ConfigurationError, "Expected fields"):
            load_text(text)

    def test_loaded_settings_are_validated(self) -> None:
        for name, reason in (("move", "costs"), ("sync", "sync")):
            with self.assertRaisesRegex(ConfigurationError, reason):
                load_changed(name, 0)


class Numbers(TestCase):
    def assert_refused(self, name: str, value: Json) -> None:
        with self.assertRaisesRegex(ConfigurationError, name):
            load_changed(name, value)

    def test_whole_number_fields(self) -> None:
        values: tuple[Json, ...] = (None, "1", True, 1.5, [1])
        for value in values:
            self.assert_refused("pickup", value)

    def test_decimal_fields(self) -> None:
        load_changed("max_gradient", 0.5)
        load_changed("max_gradient", 5)
        for value in ("1", False):
            self.assert_refused("max_gradient", value)

    def test_numbers_are_finite(self) -> None:
        for value in (float("nan"), float("inf"), 10 ** 400):
            with self.assertRaisesRegex(ConfigurationError, "not finite"):
                load_changed("max_gradient", value)

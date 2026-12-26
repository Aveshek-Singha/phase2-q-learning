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


def load_rewards(changes: dict[str, Json]) -> None:
    load_text(json.dumps({"rewards": REWARDS._asdict() | changes}))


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
        for text in ("null", "[]", "{}", '{"rewards": 1}'):
            with self.assertRaisesRegex(ConfigurationError, "Expected"):
                load_text(text)

    def test_unknown_field(self) -> None:
        with self.assertRaisesRegex(ConfigurationError, "Expected fields"):
            load_rewards({"bonus": 1})

    def test_loaded_rewards_are_validated(self) -> None:
        with self.assertRaisesRegex(ConfigurationError, "costs"):
            load_rewards({"move": 0})

    def test_only_integers_are_rewards(self) -> None:
        values: tuple[Json, ...] = (None, "1", True, 1.5, [1])
        for value in values:
            with self.assertRaisesRegex(ConfigurationError, "for pickup"):
                load_rewards({"pickup": value})

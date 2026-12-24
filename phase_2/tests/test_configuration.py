import json
from logging import ERROR
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from configuration import CONFIG, is_type, parse, parse_section
from settings import BOARD_KEY, LAKE_KEY
from settings import ConfigurationError, Json, Rovers, Settings, Transport


class InvalidInput(TestCase):
    def assert_rejected(self, text: str, reason: str) -> None:
        with TemporaryDirectory() as folder:
            path = Path(folder) / CONFIG.name
            path.write_text(text, encoding="utf8")
            with self.assertRaisesRegex(ConfigurationError, reason):
                parse(path)

    def test_invalid_root(self) -> None:
        for text in ("null", "42", "true", "[]", '"transport"'):
            self.assert_rejected(text, "root")

    def test_invalid_sections(self) -> None:
        data: dict[str, Json] = json.loads(CONFIG.read_bytes())
        for key in Settings._fields:
            self.assert_rejected(json.dumps(data | {key: []}), key)

    def assert_logged(self, text: str, reason: str) -> None:
        with self.assertLogs("json_input", level=ERROR):
            self.assert_rejected(text, reason)

    def test_oversized_reward(self) -> None:
        data: dict[str, dict[str, Json]] = json.loads(CONFIG.read_bytes())
        board = data[BOARD_KEY] | {"move": 10 ** 400}
        self.assert_rejected(json.dumps(data | {BOARD_KEY: board}), "move")

    def test_malformed_json(self) -> None:
        self.assert_logged('{"transport":', "Invalid JSON")

    def test_excessive_nesting_is_logged_and_rejected(self) -> None:
        text = "[" * 50_000 + "]" * 50_000
        self.assert_logged(text, "Invalid JSON")

    def test_nonfinite_json_number(self) -> None:
        self.assert_logged('{"transport": NaN}', "nan")

    def test_duplicate_keys(self) -> None:
        self.assert_logged('{"size": 5, "size": 3}', "Duplicate")

    def test_exponent_overflow(self) -> None:
        self.assert_logged('{"size": 1e999}', "Nonfinite")

    def test_missing_file(self) -> None:
        with TemporaryDirectory() as folder:
            with self.assertLogs("json_input", level=ERROR):
                with self.assertRaises(ConfigurationError):
                    parse(Path(folder) / CONFIG.name)


class Validation(TestCase):
    def test_reordered_sections_keep_their_models(self) -> None:
        data: dict[str, Json] = json.loads(CONFIG.read_bytes())
        with TemporaryDirectory() as folder:
            path = Path(folder) / CONFIG.name
            path.write_text(json.dumps(data, sort_keys=True), encoding="utf8")
            self.assertEqual(parse(path), parse(CONFIG))

    def test_boolean_is_not_a_number(self) -> None:
        self.assertFalse(is_type(True, int))
        self.assertFalse(is_type(False, float))

    def test_endpoint_pair_requires_two_integers(self) -> None:
        self.assertTrue(is_type((10, 2), tuple[int, int]))
        self.assertFalse(is_type((10,), tuple[int, int]))
        self.assertFalse(is_type((10, 2.5), tuple[int, int]))
        self.assertFalse(is_type(10, tuple[int, int]))

    def test_fixed_tuple_matches_each_declared_position(self) -> None:
        self.assertTrue(is_type((1, 2.5, 3), tuple[int, float, int]))
        self.assertFalse(is_type((1, 2.5), tuple[int, float, int]))
        self.assertFalse(is_type((1, 2.5, 3, 4), tuple[int, float, int]))
        self.assertFalse(is_type((1, 2.5, 3.5), tuple[int, float, int]))

    def test_variable_tuple_checks_all_items(self) -> None:
        self.assertTrue(is_type((1, 2, 3), tuple[int, ...]))
        self.assertFalse(is_type((1, 2, 3.5), tuple[int, ...]))

    def test_missing_settings(self) -> None:
        with self.assertRaises(ConfigurationError):
            parse_section(Transport, {})

    def test_invalid_numeric_fields(self) -> None:
        data: dict[str, Json] = json.loads(CONFIG.read_bytes())[LAKE_KEY]
        invalid: list[Json] = [None, "10", True, [1], {"value": 1}]
        for bad in invalid:
            with self.assertRaisesRegex(ConfigurationError, "pads"):
                parse_section(Rovers, data | {"pads": [10, bad]})

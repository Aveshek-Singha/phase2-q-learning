import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from configuration import CONFIG, is_type, parse, section, validate
from settings import ConfigurationError, Json, Settings, Transport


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

    def test_malformed_json(self) -> None:
        with self.assertLogs("json_input", level="ERROR"):
            self.assert_rejected('{"transport":', "Invalid JSON")

    def test_excessive_nesting_is_logged_and_rejected(self) -> None:
        text = "[" * 50_000 + "]" * 50_000
        with self.assertLogs("json_input", level="ERROR"):
            self.assert_rejected(text, "Invalid JSON")

    def test_duplicate_keys(self) -> None:
        with self.assertLogs("json_input", level="ERROR"):
            self.assert_rejected('{"size": 5, "size": 3}', "Duplicate")

    def test_exponent_overflow(self) -> None:
        with self.assertLogs("json_input", level="ERROR"):
            self.assert_rejected('{"size": 1e999}', "Nonfinite")

    def test_missing_file(self) -> None:
        with TemporaryDirectory() as folder:
            with self.assertLogs("json_input", level="ERROR"):
                with self.assertRaises(ConfigurationError):
                    parse(Path(folder) / CONFIG.name)


class Validation(TestCase):
    def test_reordered_sections_keep_their_models(self) -> None:
        data: dict[str, Json] = json.loads(CONFIG.read_bytes())
        with TemporaryDirectory() as folder:
            path = Path(folder) / CONFIG.name
            path.write_text(json.dumps(data, sort_keys=True), encoding="utf8")
            self.assertEqual(parse(path), parse(CONFIG))

    def test_configured_limits(self) -> None:
        board = validate(parse(CONFIG)).transport
        self.assertEqual(board.test_limit, 10)
        self.assertLess(board.episodes, 20_000)

    def test_boolean_is_not_a_number(self) -> None:
        self.assertFalse(is_type(True, int))
        self.assertFalse(is_type(False, float))

    def test_endpoint_pair_requires_two_integers(self) -> None:
        self.assertTrue(is_type((10, 2), tuple[int, int]))
        self.assertFalse(is_type((10,), tuple[int, int]))
        self.assertFalse(is_type((10, 2.5), tuple[int, int]))
        self.assertFalse(is_type(10, tuple[int, int]))

    def test_nonfinite_json_number(self) -> None:
        with TemporaryDirectory() as folder:
            path = Path(folder) / CONFIG.name
            path.write_text('{"transport": NaN}', encoding="utf8")
            with self.assertLogs("json_input", level="ERROR"):
                with self.assertRaisesRegex(ConfigurationError, "nan"):
                    parse(path)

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
            section(Transport, {})

    def test_invalid_rate(self) -> None:
        data = parse(CONFIG)
        with self.assertRaises(ConfigurationError):
            validate(data._replace(rovers=data.rovers._replace(flip=0.0)))

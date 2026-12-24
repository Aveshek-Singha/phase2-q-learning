from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from configuration import CONFIG, is_type, parse, section, validate
from settings import ConfigurationError, Transport


class Validation(TestCase):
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
            with self.assertRaisesRegex(ConfigurationError, "NaN"):
                parse(path)

    def test_invalid_grid(self) -> None:
        data = parse(CONFIG)
        with self.assertRaises(ConfigurationError):
            validate(data._replace(transport=data.transport._replace(size=1)))

    def test_missing_settings(self) -> None:
        with self.assertRaises(ConfigurationError):
            section(Transport, {})

    def test_invalid_rate(self) -> None:
        data = parse(CONFIG)
        with self.assertRaises(ConfigurationError):
            validate(data._replace(rovers=data.rovers._replace(flip=0.0)))

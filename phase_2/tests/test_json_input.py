from unittest import TestCase

from json_input import load, parse_json
from settings import CONFIG


class JsonInput(TestCase):
    def test_load_returns_raw_bytes(self) -> None:
        raw = load(CONFIG)
        self.assertEqual(raw, CONFIG.read_bytes())

    def test_parse_json_needs_no_file(self) -> None:
        raw = b'{"size": 5}'
        self.assertEqual(parse_json(raw), {"size": 5})

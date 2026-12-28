"""Check how config.json is read."""
import json
from unittest import TestCase

from bounds import MOST_TICKS
from config_file import load_limits
from rules import CONFIG_FILE
from settings import ConfigurationError, Json
from tests.text_files import load_text
from world import Limits


def load_data(data: Json) -> Limits:
    return load_text(load_limits, json.dumps(data))


def change_limit(name: str, value: int) -> Json:
    """Two correct limits, one of them replaced."""
    return dict(Limits(9, 9)._asdict()) | {name: value}


class Reading(TestCase):
    def test_saved_limits(self) -> None:
        self.assertEqual(load_limits(CONFIG_FILE), Limits(60, 8))

    def test_names_decide_and_not_the_order(self) -> None:
        limits = load_data({"escape": 1, "horizon": 2})
        self.assertEqual(limits, Limits(horizon=2, escape=1))

    def test_limits_are_positive(self) -> None:
        for name in Limits._fields:
            with self.assertRaisesRegex(ConfigurationError, "positive"):
                load_data(change_limit(name, 0))

    def test_limits_have_an_upper_bound(self) -> None:
        highest = Limits(MOST_TICKS, MOST_TICKS)
        self.assertEqual(load_data(dict(highest._asdict())), highest)
        for name in Limits._fields:
            with self.assertRaisesRegex(ConfigurationError, "exceeds"):
                load_data(change_limit(name, MOST_TICKS + 1))

    def test_missing_limit(self) -> None:
        with self.assertRaisesRegex(ConfigurationError, "Expected fields"):
            load_data({"horizon": 2})

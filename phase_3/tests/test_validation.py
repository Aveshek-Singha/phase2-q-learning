"""Check which rewards the shuttle task accepts."""
from unittest import TestCase

from settings import ConfigurationError, Rewards, Settings
from tests.scenes import REWARDS
from validation import validate


class Limits(TestCase):
    def assert_accepted(self, rewards: Rewards) -> None:
        settings = Settings(rewards)
        self.assertEqual(validate(settings), settings)

    def assert_refused(self, reason: str, rewards: Rewards) -> None:
        with self.assertRaisesRegex(ConfigurationError, reason):
            validate(Settings(rewards))

    def test_costs_are_negative(self) -> None:
        self.assert_refused("costs", REWARDS._replace(move=0))
        self.assert_refused("costs", REWARDS._replace(collision=0))

    def test_bonuses_are_positive(self) -> None:
        self.assert_refused("bonuses", REWARDS._replace(pickup=0))
        self.assert_refused("bonuses", REWARDS._replace(delivery=0))

    def test_three_hits_in_one_turn_stay_in_range(self) -> None:
        self.assert_accepted(REWARDS._replace(move=-2, collision=-16))
        too_low = REWARDS._replace(move=-3, collision=-16)
        self.assert_refused("reward limit", too_low)

    def test_pickup_bonus_stays_in_range(self) -> None:
        self.assert_accepted(REWARDS._replace(pickup=50))
        self.assert_refused("reward limit", REWARDS._replace(pickup=51))

    def test_delivery_bonus_stays_in_range(self) -> None:
        self.assert_accepted(REWARDS._replace(delivery=50))
        self.assert_refused("reward limit", REWARDS._replace(delivery=51))

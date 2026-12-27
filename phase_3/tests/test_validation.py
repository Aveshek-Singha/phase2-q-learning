"""Check which rewards the shuttle task accepts."""
from unittest import TestCase

from configuration import SETTINGS
from settings import ConfigurationError, Learning, Rewards
from tests.scenes import REWARDS
from validation import validate

LEARNING = SETTINGS.learning


class RewardLimits(TestCase):
    def assert_accepted(self, rewards: Rewards) -> None:
        settings = SETTINGS._replace(rewards=rewards)
        self.assertEqual(validate(settings), settings)

    def assert_refused(self, reason: str, rewards: Rewards) -> None:
        with self.assertRaisesRegex(ConfigurationError, reason):
            validate(SETTINGS._replace(rewards=rewards))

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


class LearningLimits(TestCase):
    def assert_refused(self, reason: str, *versions: Learning) -> None:
        for learning in versions:
            with self.assertRaisesRegex(ConfigurationError, reason):
                validate(SETTINGS._replace(learning=learning))

    def test_seed_and_size(self) -> None:
        validate(SETTINGS._replace(learning=LEARNING._replace(seed=0)))
        self.assert_refused("seed", LEARNING._replace(seed=-1))
        self.assert_refused("hidden", LEARNING._replace(hidden=0))

    def test_rates_stay_between_zero_and_one(self) -> None:
        gammas = (LEARNING._replace(gamma=rate) for rate in (0, 1))
        self.assert_refused("gamma", *gammas)
        rates = (LEARNING._replace(learning_rate=rate) for rate in (0, 1))
        self.assert_refused("learning rate", *rates)

    def test_gradient_limit_is_positive(self) -> None:
        self.assert_refused("gradient", LEARNING._replace(max_gradient=0))

    def test_batch_fits_the_warm_up_and_the_memory(self) -> None:
        equal = LEARNING._replace(batch=4, warm_up=4, capacity=4)
        validate(SETTINGS._replace(learning=equal))
        self.assert_refused("batch", equal._replace(batch=5))
        self.assert_refused("batch", equal._replace(batch=0))
        self.assert_refused("warm-up", equal._replace(capacity=3))

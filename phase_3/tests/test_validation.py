"""Check which settings the shuttle task accepts."""
from unittest import TestCase

from configuration import SETTINGS
from settings import ConfigurationError, Learning, Rewards, Settings, Training
from tests.scenes import REWARDS
from validation import validate

LEARNING, TRAINING = SETTINGS.learning, SETTINGS.training
type Section = Rewards | Learning | Training


def insert_section(section: Section) -> Settings:
    """Replace the section of the saved settings that has this type."""
    name = type(section).__name__.lower()
    return Settings(**SETTINGS._asdict() | {name: section})


class Checks(TestCase):
    def assert_accepted(self, section: Section) -> None:
        settings = insert_section(section)
        self.assertEqual(validate(settings), settings)

    def assert_refused(self, reason: str, *sections: Section) -> None:
        for settings in map(insert_section, sections):
            with self.assertRaisesRegex(ConfigurationError, reason):
                validate(settings)


class RewardLimits(Checks):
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

    def test_bonuses_stay_in_range(self) -> None:
        self.assert_accepted(REWARDS._replace(pickup=50, delivery=50))
        self.assert_refused("reward limit", REWARDS._replace(pickup=51))
        self.assert_refused("reward limit", REWARDS._replace(delivery=51))


class LearningLimits(Checks):
    def test_seed_and_size(self) -> None:
        self.assert_accepted(LEARNING._replace(seed=0))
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
        self.assert_accepted(equal)
        self.assert_refused("batch", equal._replace(batch=5))
        self.assert_refused("batch", equal._replace(batch=0))
        self.assert_refused("warm-up", equal._replace(capacity=3))


class TrainingLimits(Checks):
    def test_rounds_and_sync_are_positive(self) -> None:
        self.assert_refused("rounds", TRAINING._replace(rounds=0))
        self.assert_refused("sync", TRAINING._replace(sync=0))

    def test_random_moves(self) -> None:
        self.assert_accepted(TRAINING._replace(floor=0, decay=1))
        self.assert_accepted(TRAINING._replace(floor=1))
        floors = (TRAINING._replace(floor=floor) for floor in (-0.1, 1.1))
        self.assert_refused("floor", *floors)
        decays = (TRAINING._replace(decay=decay) for decay in (0, 1.1))
        self.assert_refused("decay", *decays)

    def test_steps_stay_below_the_assignment_limit(self) -> None:
        self.assert_accepted(TRAINING._replace(steps=1_499_999))
        budgets = (TRAINING._replace(steps=steps) for steps in (0, 1_500_000))
        self.assert_refused("step budget", *budgets)

    def test_last_turn_keeps_collisions_below_the_limit(self) -> None:
        self.assert_accepted(TRAINING._replace(collisions=3_996))
        budgets = (TRAINING._replace(collisions=most) for most in (0, 3_997))
        self.assert_refused("collision budget", *budgets)

    def test_time_stays_below_ten_minutes(self) -> None:
        self.assert_accepted(TRAINING._replace(seconds=599))
        budgets = (TRAINING._replace(seconds=most) for most in (0, 600))
        self.assert_refused("time budget", *budgets)

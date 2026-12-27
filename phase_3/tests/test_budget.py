"""Check that every limit ends the training at the right moment."""
from unittest import TestCase

from budget import list_stops, measure_seconds, start_timer
from tests.practice import create_clock, create_short
from training import Stop, Tally


class Limits(TestCase):
    def assert_stops(self, tally: Tally, *expected: Stop) -> None:
        self.assertEqual(list_stops(create_short(), tally), expected)

    def test_steps(self) -> None:
        self.assert_stops(Tally(steps=39))
        self.assert_stops(Tally(steps=40), Stop.STEPS)

    def test_collisions(self) -> None:
        self.assert_stops(Tally(collisions=99))
        self.assert_stops(Tally(collisions=100), Stop.COLLISIONS)
        self.assert_stops(Tally(collisions=102), Stop.COLLISIONS)

    def test_time_counts_from_the_start(self) -> None:
        trainer = create_short(clock=create_clock(5, 64.9, 65))
        self.assertEqual(list_stops(trainer, Tally()), ())
        self.assertEqual(list_stops(trainer, Tally()), (Stop.TIME,))

    def test_every_reached_limit_is_listed(self) -> None:
        trainer = create_short(clock=create_clock(0, 60))
        tally = Tally(steps=40, collisions=100)
        self.assertEqual(list_stops(trainer, tally), tuple(Stop))


class Measurement(TestCase):
    def test_seconds_since_the_start(self) -> None:
        timer = start_timer(create_clock(3, 10))
        self.assertEqual(measure_seconds(timer), 7)

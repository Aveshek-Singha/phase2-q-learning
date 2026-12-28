"""Check the points of the training curves with numbers by hand."""
from math import isnan
from unittest import TestCase

from curves import create_rate, list_rates
from training import Tally

BEFORE = Tally(500, 7, deliveries=10, rewards=-90, updates=4, loss=3)
AFTER = Tally(2_500, 9, deliveries=40, rewards=30, updates=14, loss=8)
# The steps of one full run.
LENGTH = 100


class Points(TestCase):
    def test_collisions_add_up_and_the_rest_is_a_mean(self) -> None:
        rate = create_rate(LENGTH, BEFORE, AFTER)
        self.assertEqual(rate, (2_500, 9, 6, 1.5, 0.5))

    def test_loss_is_unknown_before_the_first_update(self) -> None:
        after = Tally(steps=100, deliveries=1, rewards=-7)
        rate = create_rate(LENGTH, Tally(), after)
        self.assertEqual(rate[:4], (100, 0, -7, 1))
        self.assertTrue(isnan(rate.loss))

    def test_first_run_gives_the_length(self) -> None:
        history = Tally(), Tally(4, rewards=8), Tally(6, rewards=6)
        rate, = list_rates(history)
        self.assertEqual(rate.rewards, 4)

    def test_last_total_always_has_a_point(self) -> None:
        for runs, steps in ((100, [50, 100]), (101, [50, 100, 101])):
            history = tuple(Tally(steps=step) for step in range(runs + 1))
            rates = list_rates(history)
            self.assertEqual([rate.steps for rate in rates], steps)

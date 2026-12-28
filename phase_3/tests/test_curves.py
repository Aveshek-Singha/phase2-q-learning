"""Check the points of the training curves with numbers by hand."""
from math import isnan
from unittest import TestCase

from curves import create_rate, list_rates
from training import Tally

BEFORE = Tally(steps=500, collisions=7, deliveries=10, updates=4, loss=3)
AFTER = Tally(steps=2_500, collisions=9, deliveries=40, updates=14, loss=8)


class Points(TestCase):
    def test_collisions_add_up_and_the_rest_is_a_mean(self) -> None:
        self.assertEqual(create_rate(BEFORE, AFTER), (2_500, 9, 15, 0.5))

    def test_loss_is_unknown_before_the_first_update(self) -> None:
        rate = create_rate(Tally(), Tally(steps=100, deliveries=1))
        self.assertEqual(rate[:3], (100, 0, 10))
        self.assertTrue(isnan(rate.loss))

    def test_last_total_always_has_a_point(self) -> None:
        for runs, steps in ((100, [50, 100]), (101, [50, 100, 101])):
            history = tuple(Tally(steps=step) for step in range(runs + 1))
            rates = list_rates(history)
            self.assertEqual([rate.steps for rate in rates], steps)

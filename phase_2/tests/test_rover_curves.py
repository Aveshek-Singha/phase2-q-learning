"""Check the plotted training values, not the look of the chart."""
from math import isnan
from unittest import TestCase

import numpy as np
from matplotlib.axes import Axes

from rover_curves import create_rate, draw_training, list_rates
from rover_style import TITLES
from tests.policies import IDLE
from training import Counts, Sample

SAMPLES = (
    Sample(0, 1.0, Counts(), IDLE),
    Sample(10, 0.6, Counts(reward=-50, collisions=20), IDLE),
    Sample(14, 0.2, Counts(reward=80, collisions=2), IDLE),
)


def read_line(axis: Axes) -> list[list[float]]:
    points: list[list[float]] = np.asarray(axis.lines[0].get_xydata()).tolist()
    return points


class Training(TestCase):
    def test_rate_is_a_mean_over_its_own_windows(self) -> None:
        self.assertEqual(create_rate(*SAMPLES[:2]), (10, -5, 2, 0.6))
        self.assertEqual(create_rate(*SAMPLES[1:]), (14, 20, 0.5, 0.2))

    def test_untrained_sample_has_a_chance_but_no_means(self) -> None:
        window, reward, collisions, chance = list_rates(SAMPLES)[0]
        self.assertEqual((window, chance), (0, 1))
        self.assertTrue(isnan(reward))
        self.assertTrue(isnan(collisions))

    def test_each_panel_shows_one_value(self) -> None:
        reward, collisions, chance = draw_training(list_rates(SAMPLES)).axes
        self.assertEqual(read_line(reward)[1:], [[10, -5], [14, 20]])
        self.assertEqual(read_line(collisions)[1:], [[10, 2], [14, 0.5]])
        self.assertEqual(read_line(chance), [[0, 1], [10, 0.6], [14, 0.2]])

    def test_panels_are_named_and_show_zero(self) -> None:
        axes = draw_training(list_rates(SAMPLES)).axes
        names = tuple(axis.get_title() for axis in axes)
        self.assertEqual(names, TITLES)
        for axis in axes:
            low, high = axis.get_ylim()
            self.assertTrue(low <= 0 <= high)

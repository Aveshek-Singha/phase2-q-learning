"""Check the plotted values, not the appearance of the charts."""
from statistics import mean
from unittest import TestCase

import numpy as np
from matplotlib.axes import Axes
from matplotlib.figure import Figure

from item_plots import draw_items
from learning_plots import average_rewards, draw_learning, plot_deliveries
from tests.constants import SMALL
from tests.runs import train_once
from transport_eval import summarize

RUN = train_once(SMALL)


def read_labels(axis: Axes) -> list[str]:
    return [text.get_text() for text in axis.texts]


class Learning(TestCase):
    def test_delivery_line_uses_every_check(self) -> None:
        axis = Figure().add_subplot()
        plot_deliveries(axis, RUN.checks)
        points = np.asarray(axis.lines[0].get_xydata()).tolist()
        results = tuple(summarize(check) for check in RUN.checks)
        expected = [[row.episodes, row.delivered] for row in results]
        self.assertEqual(points, expected)

    def test_reward_average_covers_a_full_window(self) -> None:
        self.assertEqual(average_rewards((2, 4, 9), 2), [3.0, 6.5])

    def test_reward_line_starts_after_a_full_window(self) -> None:
        line = draw_learning(RUN).axes[1].lines[0]
        point, = np.asarray(line.get_xydata()).tolist()
        self.assertEqual(point[0], SMALL.episodes)
        average = mean(trip.path.reward for trip in RUN.trips)
        self.assertAlmostEqual(point[1], average)

    def test_item_panel_shows_the_last_check(self) -> None:
        grid = draw_learning(RUN).axes[2]
        expected = Figure().add_subplot()
        draw_items(expected, RUN.checks[-1])
        self.assertEqual(read_labels(grid), read_labels(expected))

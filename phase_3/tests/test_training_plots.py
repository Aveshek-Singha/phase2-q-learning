"""Check the plotted training values, not the look of the chart."""
from unittest import TestCase

from charts import LIMIT_LABEL, Rate
from tests.marks import read_points
from training_plots import draw_training

RATES = Rate(100, 5, -6.0, 1.5, 9.0), Rate(200, 8, 2.0, 3.0, 4.0)


class Training(TestCase):
    def setUp(self) -> None:
        self.figure = draw_training(RATES)

    def test_each_panel_shows_one_value(self) -> None:
        lines = (axis.lines[-1] for axis in self.figure.axes)
        collisions, rewards, deliveries, loss = map(read_points, lines)
        self.assertEqual(collisions, [[100, 5], [200, 8]])
        self.assertEqual(rewards, [[100, -6], [200, 2]])
        self.assertEqual(deliveries, [[100, 1.5], [200, 3]])
        self.assertEqual(loss, [[100, 9], [200, 4]])

    def test_panels_are_named_and_show_zero(self) -> None:
        words = [axis.get_title().split()[0] for axis in self.figure.axes]
        self.assertEqual(words, ["Collisions", "Reward", "Deliveries", "Loss"])
        bottoms = [axis.get_ylim()[0] for axis in self.figure.axes]
        self.assertEqual(bottoms, [0, -6, 0, 0])

    def test_limit_is_visible_and_explained(self) -> None:
        axis, *_ = self.figure.axes
        limit, _ = axis.lines
        self.assertEqual(read_points(limit), [[0, 4_000], [1, 4_000]])
        self.assertGreater(axis.get_ylim()[1], 4_000)
        text, = self.figure.legends[0].get_texts()
        self.assertEqual(text.get_text(), LIMIT_LABEL)

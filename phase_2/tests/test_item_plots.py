"""Check the result shown for each pickup cell."""
from unittest import TestCase

import numpy as np
from matplotlib.figure import Figure

from item_plots import create_label, draw_items
from journey import Check, Summary
from plot_style import INK, SURFACE
from tests.constants import CELLS, DOWN_RIGHT, GRID, SIZE, STATES
from transport_eval import evaluate

FAILING = Check(0, evaluate((DOWN_RIGHT,) * STATES, GRID))


class Labels(TestCase):
    def test_passing_pickup_shows_its_longest_route(self) -> None:
        label = create_label(Summary(0, 25, 25, 9, 0), GRID)
        self.assertEqual(label.text, "25/25\nmax 9")

    def test_failing_pickup_shows_no_route_length(self) -> None:
        label = create_label(Summary(0, 25, 24, 10, 0), GRID)
        self.assertEqual((label.text, label.color), ("24/25\nfailed", INK))

    def test_text_turns_white_on_dark_cells(self) -> None:
        results = (Summary(0, 25, 25, steps, 0) for steps in (6, 7))
        colors = tuple(create_label(row, GRID).color for row in results)
        self.assertEqual(colors, (INK, SURFACE))


class Items(TestCase):
    def test_deliveries_are_counted_per_pickup_cell(self) -> None:
        axis = Figure().add_subplot()
        draw_items(axis, FAILING)
        labels = [text.get_text() for text in axis.texts]
        self.assertEqual(len(labels), CELLS)
        self.assertEqual(labels[0], "1/25\nfailed")
        self.assertEqual(labels[12], "3/25\nfailed")

    def test_failing_cells_have_no_color(self) -> None:
        axis = Figure().add_subplot()
        draw_items(axis, FAILING)
        image, = axis.images
        values = np.asarray(image.get_array(), dtype=float)
        self.assertTrue(np.isnan(values).all())

    def test_panel_has_a_title_and_board_numbers(self) -> None:
        axis = Figure().add_subplot()
        draw_items(axis, FAILING)
        names = [label.get_text() for label in axis.get_xticklabels()]
        self.assertEqual(names, [str(number + 1) for number in range(SIZE)])
        self.assertIn("by pickup", axis.get_title())

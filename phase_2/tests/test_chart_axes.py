"""Check board coordinates and labels shared by the charts."""
from unittest import TestCase

from matplotlib.figure import Figure
from matplotlib.patches import Patch

from chart_axes import add_label, add_legend, locate, show_board
from plot_style import ABOVE, Label


class Board(TestCase):
    def test_cells_map_to_column_then_row(self) -> None:
        self.assertEqual(locate(7, 5), (2, 1))
        self.assertEqual(locate(24, 5), (4, 4))

    def test_board_numbers_start_at_one_on_top(self) -> None:
        axis = Figure().add_subplot()
        show_board(axis, 3)
        names = [label.get_text() for label in axis.get_yticklabels()]
        self.assertEqual(names, ["1", "2", "3"])
        self.assertTrue(axis.yaxis_inverted())

    def test_label_keeps_its_text(self) -> None:
        axis = Figure().add_subplot()
        add_label(axis, (0, 0), Label("Start", ABOVE))
        self.assertEqual(axis.texts[0].get_text(), "Start")

    def test_legend_names_its_marks_in_order(self) -> None:
        figure = Figure()
        add_legend(figure, (Patch(label="First"), Patch(label="Second")))
        names = [text.get_text() for text in figure.legends[0].get_texts()]
        self.assertEqual(names, ["First", "Second"])

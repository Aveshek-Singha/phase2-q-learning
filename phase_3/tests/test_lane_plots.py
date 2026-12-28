"""Check which moves the panels show and in which color."""
from unittest import TestCase

from matplotlib.axes import Axes
from matplotlib.colors import to_hex
from matplotlib.figure import Figure
from matplotlib.text import Annotation

from charts import LOAD_COLORS, OTHER_COLOR, ROUTES_TITLE
from lane_plots import draw_lanes
from tests.detours import LOOP, STUCK, Turns
from tests.marks import read_points
from tests.routes import create_policy
from tests.scenes import EMPTY, LAYOUT, LOADED


def draw(turns: Turns) -> Figure:
    return draw_lanes(create_policy(turns), LAYOUT)


def list_marks(axis: Axes) -> list[Annotation]:
    return [item for item in axis.texts if isinstance(item, Annotation)]


def list_names(axis: Axes) -> list[Annotation]:
    """An arrow has no text."""
    return [item for item in list_marks(axis) if item.get_text()]


def count_arrows(axis: Axes, color: str) -> int:
    marks = list_marks(axis)
    patches = (mark.arrow_patch for mark in marks if mark.arrow_patch)
    return sum(to_hex(patch.get_edgecolor()) == color for patch in patches)


class Panels(TestCase):
    def test_routes_have_the_color_of_their_load(self) -> None:
        loaded, empty, both = draw(LOOP).axes
        self.assertEqual(count_arrows(loaded, LOAD_COLORS[LOADED]), 4)
        self.assertEqual(count_arrows(empty, LOAD_COLORS[EMPTY]), 6)
        self.assertEqual(count_arrows(both, LOAD_COLORS[LOADED]), 4)
        self.assertEqual(count_arrows(both, LOAD_COLORS[EMPTY]), 6)

    def test_other_moves_are_gray(self) -> None:
        """East of four rows, the last cell leads into the wall."""
        loaded, _, both = draw(LOOP).axes
        self.assertEqual(count_arrows(loaded, OTHER_COLOR), 16)
        self.assertEqual(len(loaded.lines), 4)
        self.assertEqual(count_arrows(both, OTHER_COLOR), 0)

    def test_stuck_courier_is_a_dot_on_its_route(self) -> None:
        *_, both = draw(STUCK).axes
        dot, = both.lines
        self.assertEqual(dot.get_color(), LOAD_COLORS[EMPTY])
        self.assertEqual(read_points(dot), [[4, 2]])

    def test_places_and_marks_are_named(self) -> None:
        figure = draw(LOOP)
        *_, both = figure.axes
        places = [(item.get_text(), item.xy) for item in list_names(both)]
        self.assertEqual(places, [("A", (0, 2)), ("B", (4, 2))])
        self.assertEqual(both.get_title(), ROUTES_TITLE)
        self.assertEqual(len(figure.legends[0].get_texts()), 4)

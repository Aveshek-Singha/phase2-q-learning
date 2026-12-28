"""Check that the picture shows the walls and the gate."""
from unittest import TestCase

from matplotlib.axes import Axes
from matplotlib.colors import to_hex
from matplotlib.figure import Figure
from matplotlib.patches import Rectangle

from maze_plot import create_caption, draw_maze
from scene_style import BACKGROUND, GATE_COLOR, WALL_COLOR
from tests.scenes import BLUEPRINT


def read_boxes(axis: Axes) -> list[tuple[float, ...]]:
    return [
        (*patch.get_xy(), patch.get_width(), patch.get_height())
        for patch in axis.patches if isinstance(patch, Rectangle)
    ]


class Maze(TestCase):
    def test_walls_come_first_and_then_the_gate(self) -> None:
        axis = draw_maze(Figure(), BLUEPRINT)
        colors = [to_hex(patch.get_facecolor()) for patch in axis.patches]
        self.assertEqual(read_boxes(axis), [*BLUEPRINT.walls, BLUEPRINT.gate])
        self.assertEqual(colors, [WALL_COLOR] * 38 + [GATE_COLOR])

    def test_whole_maze_is_visible_with_row_0_on_top(self) -> None:
        axis = draw_maze(Figure(), BLUEPRINT)
        right = max(wall.left + wall.width for wall in BLUEPRINT.walls)
        bottom = max(wall.top + wall.height for wall in BLUEPRINT.walls)
        self.assertEqual(axis.get_xlim(), (0, right))
        self.assertEqual(axis.get_ylim(), (bottom, 0))

    def test_background_is_dark_and_has_no_scales(self) -> None:
        figure = Figure()
        axis = draw_maze(figure, BLUEPRINT)
        self.assertEqual(to_hex(figure.get_facecolor()), BACKGROUND)
        self.assertFalse(axis.axison)

    def test_caption_is_empty_at_first(self) -> None:
        self.assertEqual(create_caption(Figure()).get_text(), "")

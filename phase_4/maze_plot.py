"""Draw what never moves: the walls, the gate and the background."""
from matplotlib.axes import Axes
from matplotlib.figure import Figure
from matplotlib.patches import Rectangle
from matplotlib.text import Text

from layout import Blueprint
from scene_style import (
    BACKGROUND, CAPTION_PLACE, CAPTION_SIZE, GATE_COLOR, MAZE_AREA,
    MAZE_SIZE, TEXT_COLOR, WALL_COLOR,
)
from shapes import Box


def create_axis(figure: Figure) -> Axes:
    """One unit is one pixel of the skeleton, with row 0 on top."""
    figure.set_facecolor(BACKGROUND)
    axis = figure.add_axes(MAZE_AREA)
    axis.set(xlim=(0, MAZE_SIZE), ylim=(MAZE_SIZE, 0))
    axis.set_axis_off()
    return axis


def draw_box(axis: Axes, box: Box, color: str) -> None:
    corner = box.left, box.top
    axis.add_patch(Rectangle(corner, box.width, box.height, color=color))


def draw_maze(figure: Figure, blueprint: Blueprint) -> Axes:
    axis = create_axis(figure)
    for wall in blueprint.walls:
        draw_box(axis, wall, WALL_COLOR)
    draw_box(axis, blueprint.gate, GATE_COLOR)
    return axis


def create_caption(figure: Figure) -> Text:
    return figure.text(
        *CAPTION_PLACE, "", color=TEXT_COLOR, size=CAPTION_SIZE,
        ha="center", va="center",
    )

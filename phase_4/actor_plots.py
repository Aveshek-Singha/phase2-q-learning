"""Draw and move Pac-Man and the ghosts."""
from math import atan2, degrees

import numpy as np
from matplotlib.axes import Axes
from matplotlib.patches import Polygon, Wedge

from film import Place
from scene_style import (
    ACTOR_LAYER, FULL_TURN, GHOST_COLORS, GHOST_OUTLINE, MOUTH,
    PAC_MAN_COLOR, RADIUS,
)
from shapes import Cell


def draw_pac_man(axis: Axes) -> Wedge:
    pac_man = Wedge((0, 0), RADIUS, MOUTH, FULL_TURN - MOUTH)
    pac_man.set(color=PAC_MAN_COLOR, zorder=ACTOR_LAYER)
    axis.add_patch(pac_man)
    return pac_man


def draw_ghost(axis: Axes, color: str) -> Polygon:
    ghost = Polygon(GHOST_OUTLINE, color=color, zorder=ACTOR_LAYER)
    axis.add_patch(ghost)
    return ghost


def draw_ghosts(axis: Axes) -> tuple[Polygon, ...]:
    return tuple(draw_ghost(axis, color) for color in GHOST_COLORS)


def find_heading(way: tuple[Cell, ...]) -> float:
    """The angle of the next move. East is 0 and south is 90."""
    here, following = way[:2]
    rows = following.row - here.row
    return degrees(atan2(rows, following.column - here.column))


def turn_pac_man(pac_man: Wedge, way: tuple[Cell, ...]) -> None:
    """Without a way, Pac-Man keeps looking in the same direction."""
    if way:
        heading = find_heading(way)
        pac_man.set_theta1(heading + MOUTH)
        pac_man.set_theta2(heading + FULL_TURN - MOUTH)


def move_ghosts(
    ghosts: tuple[Polygon, ...], places: tuple[Place, ...]
) -> None:
    for ghost, place in zip(ghosts, places, strict=True):
        ghost.set_xy(np.add(GHOST_OUTLINE, place))

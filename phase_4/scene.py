"""Draw the maze once and then change only what moves.

The marks and actors change in place. Drawing all walls again for each
of the hundreds of pictures would be slow.
"""
from collections.abc import Iterable

import numpy as np
from matplotlib.axes import Axes
from matplotlib.figure import Figure
from matplotlib.lines import Line2D

from actor_plots import draw_ghosts, draw_pac_man, move_ghosts, turn_pac_man
from film import Frame, Place, Plan
from frames import find_center
from geometry import place_actor
from layout import Blueprint
from look import Look
from maze_plot import create_caption, draw_maze
from motion import Motion
from scene_style import EYES, LOOKS
from shapes import Cell


def create_marks(axis: Axes, look: Look) -> Line2D:
    marks, = axis.plot([], [], look.shape, color=look.color)
    marks.set(markersize=look.size, linewidth=look.size, zorder=look.layer)
    return marks


def move_marks(marks: Line2D, places: Iterable[Place]) -> None:
    lefts, tops = np.reshape(tuple(places), (-1, 2)).T
    marks.set_data(lefts, tops)


def list_centers(cells: Iterable[Cell]) -> Iterable[Place]:
    corners = map(place_actor, cells)
    return (find_center(Motion(corner, corner), 0) for corner in corners)


def list_eyes(ghosts: tuple[Place, ...]) -> Iterable[Place]:
    for left, top in ghosts:
        yield from (Place(left + right, top + down) for right, down in EYES)


class Scene:
    def __init__(self, figure: Figure, blueprint: Blueprint) -> None:
        axis = draw_maze(figure, blueprint)
        self.figure, self.caption = figure, create_caption(figure)
        marks = (create_marks(axis, look) for look in LOOKS)
        self.food, self.way, self.eyes = marks
        self.pac_man, self.ghosts = draw_pac_man(axis), draw_ghosts(axis)

    def show(self, frame: Frame) -> None:
        pac_man, *ghosts = frame.actors
        self.show_plan(frame.plan, pac_man)
        self.pac_man.set_center(pac_man)
        move_ghosts(self.ghosts, tuple(ghosts))
        move_marks(self.eyes, list_eyes(tuple(ghosts)))

    def show_plan(self, plan: Plan, pac_man: Place) -> None:
        """The way starts at Pac-Man, also between two cells."""
        self.caption.set_text(plan.caption)
        move_marks(self.food, list_centers(plan.food))
        move_marks(self.way, (pac_man, *list_centers(plan.way[1:])))
        turn_pac_man(self.pac_man, plan.way)

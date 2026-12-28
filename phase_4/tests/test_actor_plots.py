"""Check where Pac-Man looks and how the ghosts are drawn."""
from unittest import TestCase

import numpy as np
from matplotlib.colors import to_hex
from matplotlib.figure import Figure

from actor_plots import (
    draw_ghosts, draw_pac_man, find_heading, move_ghosts, turn_pac_man,
)
from scene_style import GHOST_COLORS, GHOST_OUTLINE, HEAD, RADIUS
from shapes import Cell
from tests.pictures import GHOSTS

HERE = Cell(5, 5)


class PacMan(TestCase):
    def test_heading_of_every_direction(self) -> None:
        """Rows grow to the south, so the angle does too."""
        headings = {(5, 6): 0, (6, 5): 90, (5, 4): 180, (4, 5): -90}
        for following, expected in headings.items():
            way = HERE, Cell(*following), Cell(0, 0)
            self.assertAlmostEqual(find_heading(way), expected)

    def test_mouth_opens_toward_the_next_cell(self) -> None:
        pac_man = draw_pac_man(Figure().add_subplot())
        self.assertEqual((pac_man.theta1, pac_man.theta2), (35, 325))
        turn_pac_man(pac_man, (HERE, Cell(6, 5)))
        self.assertEqual((pac_man.theta1, pac_man.theta2), (125, 415))

    def test_heading_stays_without_a_way(self) -> None:
        pac_man = draw_pac_man(Figure().add_subplot())
        turn_pac_man(pac_man, (HERE, Cell(6, 5)))
        turn_pac_man(pac_man, ())
        self.assertEqual((pac_man.theta1, pac_man.theta2), (125, 415))


class Ghosts(TestCase):
    def test_every_ghost_has_its_color(self) -> None:
        ghosts = draw_ghosts(Figure().add_subplot())
        colors = tuple(to_hex(ghost.get_facecolor()) for ghost in ghosts)
        self.assertEqual(colors, GHOST_COLORS)

    def test_actors_belong_to_the_picture(self) -> None:
        axis = Figure().add_subplot()
        actors = draw_pac_man(axis), *draw_ghosts(axis)
        self.assertEqual(tuple(axis.patches), actors)

    def test_head_is_a_half_circle(self) -> None:
        """Smaller row values are higher in the picture."""
        ends = (-RADIUS, 0), (RADIUS, 0)
        np.testing.assert_allclose((HEAD[0], HEAD[-1]), ends, atol=1e-9)
        self.assertAlmostEqual(min(top for _, top in HEAD), -RADIUS)

    def test_ghosts_move_to_their_places(self) -> None:
        ghosts = draw_ghosts(Figure().add_subplot())
        move_ghosts(ghosts, GHOSTS)
        for ghost, place in zip(ghosts, GHOSTS, strict=True):
            outline = np.add(GHOST_OUTLINE, place)
            corners = ghost.get_xy()[:len(outline)]
            np.testing.assert_allclose(corners, outline)

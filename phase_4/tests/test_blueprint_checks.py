"""Check which mazes and ghosts are refused."""
from unittest import TestCase

from blueprint_checks import check_blueprint
from ghosts import Leg
from layout import Blueprint
from settings import ConfigurationError
from shapes import Box, Cell, Point
from tests.scenes import BLUEPRINT, PINKY, change_ghost


class Checks(TestCase):
    def assert_refused(self, blueprint: Blueprint, reason: str) -> None:
        with self.assertRaisesRegex(ConfigurationError, reason):
            check_blueprint(blueprint)


class Boards(Checks):
    def test_saved_maze_is_accepted(self) -> None:
        self.assertEqual(check_blueprint(BLUEPRINT), BLUEPRINT)

    def test_flat_walls_are_refused(self) -> None:
        for flat in (Box(9, 9, 0, 6), Box(9, 9, 6, 0)):
            walls = *BLUEPRINT.walls, flat
            self.assert_refused(BLUEPRINT._replace(walls=walls), "wall size")
            self.assert_refused(BLUEPRINT._replace(gate=flat), "wall size")

    def test_start_must_be_on_the_grid(self) -> None:
        for start in (Cell(-1, 0), Cell(0, 19)):
            changed = BLUEPRINT._replace(start=start)
            self.assert_refused(changed, "outside the grid")

    def test_start_must_be_free(self) -> None:
        # The first cell lies on a wall, the second on the gate.
        for start in (Cell(1, 2), Cell(7, 9)):
            changed = BLUEPRINT._replace(start=start)
            self.assert_refused(changed, "inside a wall")


class Ghosts(Checks):
    def test_a_maze_needs_ghosts(self) -> None:
        self.assert_refused(BLUEPRINT._replace(ghosts=()), "ghosts")

    def test_route_needs_legs_and_a_known_restart(self) -> None:
        empty = PINKY._replace(legs=())
        self.assert_refused(change_ghost(empty), "legs of Pinky")
        for restart in (-1, len(PINKY.legs)):
            changed = PINKY._replace(restart=restart)
            self.assert_refused(change_ghost(changed), "restart of Pinky")

    def test_ghost_must_start_between_the_walls(self) -> None:
        changed = PINKY._replace(start=Point(0, 0))
        self.assert_refused(change_ghost(changed), "start of Pinky")

    def test_longest_leg(self) -> None:
        legs = Leg(32, 0, 0), Leg(0, -32, 0)
        accepted = change_ghost(PINKY._replace(legs=legs))
        self.assertEqual(check_blueprint(accepted), accepted)

    def test_wrong_legs_are_refused(self) -> None:
        wrong = Leg(33, 0, 1), Leg(0, -33, 1), Leg(1, 1, 1), Leg(5, 0, -1)
        for leg in wrong:
            changed = PINKY._replace(legs=(*PINKY.legs, leg))
            self.assert_refused(change_ghost(changed), "leg of Pinky")

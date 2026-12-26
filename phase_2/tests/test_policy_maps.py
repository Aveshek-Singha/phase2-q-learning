"""Check which moves a map lists and where its arrows go."""
from unittest import TestCase

from fleet import Kind, Move, Rover
from policy_maps import create_arrow, is_stay, list_maps
from proof import View
from rover_style import ARROW_GAP, LANE
from tests.constants import EMPTY, FLEET, LOADED
from tests.policies import CAREFUL
from verify_policy import choose_move, list_steps

EAST = Move(Rover(Kind.TYPE_A, 10, EMPTY), 3, Rover(Kind.TYPE_A, 11, EMPTY))
WEST = Move(Rover(Kind.TYPE_A, 11, LOADED), 2, Rover(Kind.TYPE_A, 10, LOADED))
SOUTH = Move(Rover(Kind.TYPE_B, 2, EMPTY), 1, Rover(Kind.TYPE_B, 7, EMPTY))
LENGTH = 1 - 2 * ARROW_GAP


class Maps(TestCase):
    def test_every_type_meets_both_lake_states(self) -> None:
        panels = tuple(chart.panel for chart in list_maps(FLEET, CAREFUL))
        west, north = Kind
        expected = (west, False), (west, True), (north, False), (north, True)
        self.assertEqual(panels, expected)

    def test_maps_hold_every_reachable_move_once(self) -> None:
        maps = list_maps(FLEET, CAREFUL)
        for kind, pair in zip(Kind, (maps[:2], maps[2:])):
            steps = list_steps(FLEET, CAREFUL, kind)
            self.assertEqual(sum(len(row.moves) for row in pair), len(steps))

    def test_moves_belong_to_the_type_and_state_of_their_map(self) -> None:
        for _, panel, moves in list_maps(FLEET, CAREFUL):
            for move in moves:
                self.assertIs(move.start.kind, panel.kind)
                view = View(move.start, panel.is_flooded)
                self.assertEqual(choose_move(FLEET, CAREFUL, view), move)


class Arrows(TestCase):
    def test_arrow_points_from_start_to_end(self) -> None:
        for move, right, down in ((EAST, 1, 0), (WEST, -1, 0), (SOUTH, 0, 1)):
            arrow = create_arrow(move, 5)
            self.assertAlmostEqual(arrow.right, right * LENGTH)
            self.assertAlmostEqual(arrow.down, down * LENGTH)

    def test_opposite_moves_use_different_lanes(self) -> None:
        east, west = create_arrow(EAST, 5), create_arrow(WEST, 5)
        self.assertAlmostEqual(east.column, ARROW_GAP)
        self.assertAlmostEqual(west.column, 1 - ARROW_GAP)
        self.assertAlmostEqual(east.row, 2 + LANE)
        self.assertAlmostEqual(west.row, 2 - LANE)
        self.assertAlmostEqual(create_arrow(SOUTH, 5).column, 2 - LANE)

    def test_only_an_unchanged_cell_is_a_stay(self) -> None:
        self.assertFalse(is_stay(EAST))
        self.assertTrue(is_stay(EAST._replace(end=EAST.start)))

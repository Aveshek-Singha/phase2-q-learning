"""Check the Manhattan distance."""
from unittest import TestCase

from heuristic import estimate_steps
from shapes import Cell
from tests.scenes import MAZE


class Estimates(TestCase):
    def test_rows_and_columns_add_up(self) -> None:
        goals = frozenset({Cell(1, 7)})
        self.assertEqual(estimate_steps(Cell(4, 5), goals), 5)
        self.assertEqual(estimate_steps(Cell(0, 9), goals), 3)
        self.assertEqual(estimate_steps(Cell(1, 7), goals), 0)

    def test_nearest_goal_counts(self) -> None:
        goals = frozenset({Cell(0, 0), Cell(9, 9)})
        self.assertEqual(estimate_steps(Cell(7, 8), goals), 3)

    def test_one_step_lowers_the_estimate_by_at_most_one(self) -> None:
        """A* needs this rule to close a node after one visit."""
        goals = frozenset({Cell(0, 0), Cell(9, 1), Cell(18, 18)})
        for cell, exits in MAZE.exits.items():
            lowest = min(estimate_steps(near, goals) for near in exits)
            self.assertGreaterEqual(lowest, estimate_steps(cell, goals) - 1)

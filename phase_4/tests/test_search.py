"""Check A* on a 3 by 3 grid before it meets the real maze."""
from collections import Counter
from itertools import pairwise
from unittest import TestCase

from search import find_path
from shapes import Cell
from tests.grids import (
    GRIDS, SMALL_GRID, START, GridProblem, count_steps, create_grid,
)

TOP = Cell(0, 1)


class Detour(TestCase):
    """S is the start, G the goal and # a wall.

    S # G
    . . .
    . . .
    """

    def test_shortest_way_around_the_wall(self) -> None:
        result = find_path(create_grid(TOP))
        path = (0, 0), (1, 0), (1, 1), (1, 2), (0, 2)
        self.assertEqual(result.path, path)

    def test_only_promising_cells_are_explored(self) -> None:
        """The way needs f = 4 at most, the bottom row has f = 6."""
        result = find_path(create_grid(TOP))
        self.assertEqual(result.explored, result.path)

    def test_no_way(self) -> None:
        result = find_path(create_grid(TOP, Cell(1, 1), Cell(2, 1)))
        self.assertEqual(result.path, ())
        self.assertEqual(result.explored, ((0, 0), (1, 0), (2, 0)))


class AllSmallGrids(TestCase):
    def test_length_equals_breadth_first_search(self) -> None:
        for grid in GRIDS:
            steps = count_steps(grid)
            expected = 0 if steps is None else steps + 1
            self.assertEqual(len(find_path(grid).path), expected)

    def test_number_of_grids_for_each_length(self) -> None:
        lengths = Counter(len(find_path(grid).path) for grid in GRIDS)
        self.assertEqual(lengths, {3: 64, 5: 8, 7: 1, 0: 55})

    def test_paths_are_connected(self) -> None:
        for grid in GRIDS:
            for cell, following in pairwise(find_path(grid).path):
                self.assertIn(following, grid.list_steps(cell))


class Goals(TestCase):
    def test_start_can_be_a_goal(self) -> None:
        problem = GridProblem(START, frozenset({START}), frozenset({START}))
        self.assertEqual(find_path(problem).path, (START,))

    def test_near_goal_behind_a_wall_can_lose(self) -> None:
        """One goal is 2 cells away, but the way to it takes 6 steps."""
        behind, open_goal = Cell(0, 2), Cell(2, 1)
        cells = frozenset(SMALL_GRID) - {TOP, Cell(1, 1)}
        problem = GridProblem(START, cells, frozenset({behind, open_goal}))
        self.assertEqual(find_path(problem).path[-1], open_goal)

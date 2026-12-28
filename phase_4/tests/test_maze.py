"""Check cells, exits and food against the rules of the skeleton."""
from itertools import product
from unittest import TestCase

from directions import Direction
from geometry import has_overlap, list_barriers
from maze import find_reachable, list_cells, shift
from rules import SIDE
from shapes import Box, Cell
from tests.scenes import BLUEPRINT, MAZE

# The skeleton draws no food in these cells around the ghost house.
HOUSE = frozenset(product((7, 8), (8, 9, 10)))
PAC_MAN = Box(287, 439, 32, 32)
START = Cell(14, 9)


def has_food(row: int, column: int) -> bool:
    """The skeleton skips the house, walls and Pac-Man."""
    if (row, column) in HOUSE:
        return False
    dot = Box(32 + 30 * column, 32 + 30 * row, 4, 4)
    barriers = *BLUEPRINT.walls, PAC_MAN
    return not any(has_overlap(dot, barrier) for barrier in barriers)


def cover_step(start: Cell, end: Cell) -> Box:
    """The whole area that Pac-Man touches during one step."""
    top, left = min(start.row, end.row), min(start.column, end.column)
    height, width = abs(start.row - end.row), abs(start.column - end.column)
    corner = 17 + 30 * left, 19 + 30 * top
    return Box(*corner, 32 + 30 * width, 32 + 30 * height)


class Food(TestCase):
    def test_food_equals_the_skeleton(self) -> None:
        cells = product(range(SIDE), repeat=2)
        expected = {cell for cell in cells if has_food(*cell)}
        self.assertEqual(MAZE.food, expected)
        self.assertEqual(len(MAZE.food), 209)

    def test_start_has_no_food(self) -> None:
        self.assertEqual(MAZE.start, START)
        self.assertEqual(MAZE.food & {START}, frozenset())


class Walls(TestCase):
    def test_directions(self) -> None:
        targets = tuple(shift(START, direction) for direction in Direction)
        names = tuple(direction.name for direction in Direction)
        self.assertEqual(names, ("NORTH", "SOUTH", "EAST", "WEST"))
        self.assertEqual(targets, ((13, 9), (15, 9), (14, 10), (14, 8)))

    def test_exits_keep_the_order_of_the_directions(self) -> None:
        self.assertEqual(MAZE.exits[START], ((14, 10), (14, 8)))
        self.assertEqual(MAZE.exits[Cell(0, 0)], ((1, 0), (0, 1)))
        self.assertEqual(MAZE.exits[Cell(18, 18)], ((17, 18), (18, 17)))

    def test_every_exit_leads_back(self) -> None:
        for cell, exits in MAZE.exits.items():
            for neighbor in exits:
                self.assertIn(cell, MAZE.exits[neighbor])

    def test_no_wall_lies_between_connected_cells(self) -> None:
        barriers = list_barriers(BLUEPRINT)
        for cell, exits in MAZE.exits.items():
            paths = (cover_step(cell, neighbor) for neighbor in exits)
            hits = (has_overlap(*pair) for pair in product(paths, barriers))
            self.assertFalse(any(hits))


class House(TestCase):
    def test_gate_keeps_pac_man_out(self) -> None:
        cells = set(MAZE.exits)
        locked = {(8, 8), (8, 9), (8, 10)}
        self.assertEqual(cells - MAZE.food - {START}, locked)

    def test_open_gate_would_let_pac_man_in(self) -> None:
        away = BLUEPRINT._replace(gate=Box(0, 0, 1, 1))
        self.assertEqual(list_cells(away) - set(MAZE.exits), {(7, 9)})

    def test_search_stops_at_cells_without_a_way(self) -> None:
        first, second, third = Cell(0, 0), Cell(0, 1), Cell(0, 2)
        exits = {first: (second,), second: (first,), third: ()}
        reached = find_reachable(exits, frozenset({first}))
        self.assertEqual(reached, {first, second})

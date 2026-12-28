"""Small tasks for A* and a second way to solve them."""
from collections.abc import Iterator
from itertools import combinations, product, starmap
from typing import NamedTuple

from heuristic import estimate_steps
from maze import find_exits
from shapes import Cell

START, GOAL = Cell(0, 0), Cell(0, 2)
SMALL_GRID = tuple(starmap(Cell, product(range(3), repeat=2)))
type Cells = frozenset[Cell]


class GridProblem(NamedTuple):
    """Walk between the free cells without any ghosts."""

    start: Cell
    cells: Cells
    goals: Cells

    def list_steps(self, node: Cell) -> tuple[Cell, ...]:
        return find_exits(self.cells, node)

    def estimate_cost(self, node: Cell) -> int:
        return estimate_steps(node, self.goals)

    def is_goal(self, node: Cell) -> bool:
        return node in self.goals


class TableProblem(NamedTuple):
    """Steps and estimates that a test writes by hand."""

    steps: dict[str, str]
    estimates: dict[str, int]
    start: str = "S"
    goal: str = "G"

    def list_steps(self, node: str) -> str:
        return self.steps[node]

    def estimate_cost(self, node: str) -> int:
        return self.estimates[node]

    def is_goal(self, node: str) -> bool:
        return node == self.goal


def create_grid(*walls: Cell) -> GridProblem:
    """A 3 by 3 grid with the start and the goal in the top corners."""
    cells = frozenset(SMALL_GRID) - set(walls)
    return GridProblem(START, cells, frozenset({GOAL}))


# Every way to put walls on the cells other than the start and goal.
CHOICES = sorted(set(SMALL_GRID) - {START, GOAL})
GRIDS = tuple(
    create_grid(*walls) for size in range(len(CHOICES) + 1)
    for walls in combinations(CHOICES, size)
)


def is_near(first: Cell, second: Cell) -> bool:
    distances = abs(first.row - second.row), abs(first.column - second.column)
    return sorted(distances) == [0, 1]


def list_layers(grid: GridProblem, layer: Cells) -> Iterator[Cells]:
    """Breadth-first search: the cells after 0, 1, 2 and more steps."""
    yield layer
    rest = grid._replace(cells=grid.cells - layer)
    pairs = product(rest.cells, layer)
    following = frozenset(cell for cell, seen in pairs if is_near(cell, seen))
    yield from list_layers(rest, following) if following else ()


def count_steps(problem: GridProblem) -> int | None:
    """The length of a shortest path, or None without any path."""
    layers = enumerate(list_layers(problem, frozenset({problem.start})))
    lengths = (steps for steps, layer in layers if layer & problem.goals)
    return next(lengths, None)

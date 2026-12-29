"""Turn walls in pixels into a grid of cells, exits and food."""
from itertools import product, starmap
from types import MappingProxyType

from directions import Direction
from geometry import is_free, list_barriers, place_actor
from layout import Blueprint, Exits, Maze
from rules import SIDE
from shapes import Cell


def list_cells(blueprint: Blueprint) -> frozenset[Cell]:
    barriers = list_barriers(blueprint)
    cells = starmap(Cell, product(range(SIDE), repeat=2))
    return frozenset(
        cell for cell in cells if is_free(place_actor(cell), barriers)
    )


def shift(cell: Cell, direction: Direction) -> Cell:
    offset = direction.value
    return Cell(cell.row + offset.row, cell.column + offset.column)


# An actor is wider than a step. A wall between two cells would
# therefore also touch an actor in one of them.
def find_exits(cells: frozenset[Cell], cell: Cell) -> tuple[Cell, ...]:
    neighbors = (shift(cell, direction) for direction in Direction)
    return tuple(neighbor for neighbor in neighbors if neighbor in cells)


def find_reachable(exits: Exits, cells: frozenset[Cell]) -> frozenset[Cell]:
    """Follow the exits until no new cell appears."""
    grown = cells.union(*(exits[cell] for cell in cells))
    return cells if grown == cells else find_reachable(exits, grown)


def build_maze(blueprint: Blueprint) -> Maze:
    """Food lies in every cell that Pac-Man can reach."""
    cells = list_cells(blueprint)
    exits = {cell: find_exits(cells, cell) for cell in cells}
    origin = frozenset({blueprint.start})
    food = find_reachable(exits, origin) - origin
    return Maze(blueprint.start, MappingProxyType(exits), food)

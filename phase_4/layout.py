"""The maze as maze.json describes it and as the search uses it."""
from collections.abc import Mapping
from typing import NamedTuple, TypeVar

from ghosts import Ghost, Leg
from shapes import Box, Cell, Point


class Blueprint(NamedTuple):
    start: Cell
    gate: Box
    walls: tuple[Box, ...]
    ghosts: tuple[Ghost, ...]


START_KEY, GATE_KEY, WALLS_KEY, GHOSTS_KEY = Blueprint._fields
NAME_KEY, GHOST_START_KEY, RESTART_KEY, LEGS_KEY = Ghost._fields
# The types that maze.json writes as a list of whole numbers.
Row = TypeVar("Row", Cell, Point, Box, Leg)
# The neighbors that Pac-Man can enter from each free cell.
type Exits = Mapping[Cell, tuple[Cell, ...]]


class Maze(NamedTuple):
    start: Cell
    exits: Exits
    food: frozenset[Cell]

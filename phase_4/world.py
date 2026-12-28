"""What Pac-Man knows when a search starts."""
from typing import NamedTuple

from ghosts import Track
from layout import Maze
from shapes import Cell


class Visit(NamedTuple):
    """The same cell at another tick is another place in the search."""

    cell: Cell
    tick: int


class World(NamedTuple):
    maze: Maze
    tracks: tuple[Track, ...]


class Limits(NamedTuple):
    """How many ticks a plan may take and how many come after food."""

    horizon: int
    escape: int

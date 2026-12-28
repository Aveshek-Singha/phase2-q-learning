"""What Pac-Man knows during the game."""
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

    def count_ticks(self) -> int:
        """How far one search can look ahead."""
        return self.horizon + self.escape


class Game(NamedTuple):
    world: World
    limits: Limits


class Turn(NamedTuple):
    """Where Pac-Man is at one tick and which food is left."""

    visit: Visit
    food: frozenset[Cell]


class GameError(RuntimeError):
    """The game ended before all food was eaten."""

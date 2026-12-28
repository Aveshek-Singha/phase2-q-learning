"""The four moves of Pac-Man. The search has no wait action."""
from enum import Enum

from shapes import Cell


class Direction(Enum):
    """Each value is the change of row and column."""

    NORTH = Cell(-1, 0)
    SOUTH = Cell(1, 0)
    EAST = Cell(0, 1)
    WEST = Cell(0, -1)

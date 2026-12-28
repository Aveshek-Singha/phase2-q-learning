"""Places on the grid and on the screen."""
from typing import NamedTuple


class Cell(NamedTuple):
    """A place on the grid. Row 0 is the northern edge."""

    row: int
    column: int


class Point(NamedTuple):
    """The top left corner of an actor in pixels."""

    left: int
    top: int


class Box(NamedTuple):
    """A wall, the gate or the area of an actor in pixels."""

    left: int
    top: int
    width: int
    height: int

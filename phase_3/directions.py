"""The four moves of a courier. The task has no wait action."""
from enum import IntEnum


class Direction(IntEnum):
    NORTH = 0
    SOUTH = 1
    EAST = 2
    WEST = 3


# Change of row and column. Row 0 is the northern edge.
OFFSETS = {
    Direction.NORTH: (-1, 0),
    Direction.SOUTH: (1, 0),
    Direction.EAST: (0, 1),
    Direction.WEST: (0, -1),
}

UNDO = (Direction.WEST, Direction.EAST, Direction.NORTH, Direction.SOUTH)

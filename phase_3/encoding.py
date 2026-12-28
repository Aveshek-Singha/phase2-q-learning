"""Rotate observations and action labels together."""
from functools import lru_cache
from math import copysign, sqrt

from brain import Features
from directions import UNDO, Direction
from rules import (
    CENTER, EDGE, LOAD_SCALE, OBSERVATIONS, POSITION_SCALE, SIZE,
)
from shuttle import Observation


def list_ends(observation: Observation) -> tuple[int, int]:
    ends = observation.pickup, observation.dropoff
    return ends if observation.has_item else ends[::-1]


def measure_offset(start: int, end: int) -> Features:
    rows = end // SIZE - start // SIZE
    columns = end % SIZE - start % SIZE
    return rows / EDGE, columns / EDGE


def rotate(cell: int) -> int:
    row, column = divmod(cell, SIZE)
    return column * SIZE + EDGE - row


def is_aligned(start: int, end: int) -> bool:
    down, right = measure_offset(start, end)
    return all((down >= 0, right > 0))


def rotate_by(cell: int, count: int) -> int:
    if count <= 0:
        return cell
    return rotate_by(rotate(cell), count - 1)


@lru_cache(maxsize=OBSERVATIONS)
def rotations(obs: Observation) -> int:
    start, end = list_ends(obs)
    for count in range(len(Direction)):
        if is_aligned(rotate_by(start, count), rotate_by(end, count)):
            return count
    raise ValueError("The endpoints must differ")


def undo_turns(direction: Direction, count: int) -> Direction:
    if count <= 0:
        return direction
    return undo_turns(UNDO[direction], count - 1)


def physical(obs: Observation, direction: Direction) -> Direction:
    return undo_turns(direction, rotations(obs))


def oriented(obs: Observation, cell: int) -> int:
    return rotate_by(cell, rotations(obs))


def stretch(value: float) -> float:
    return copysign(sqrt(abs(value)), value)


@lru_cache(maxsize=OBSERVATIONS)
def encode(observation: Observation) -> Features:
    start, end = list_ends(observation)
    cells = observation.cell, start, end
    pos, a, b = (oriented(observation, c) for c in cells)
    offsets = measure_offset(pos, b) + measure_offset(a, b)
    location = tuple(x * POSITION_SCALE for x in measure_offset(CENTER, pos))
    return *map(stretch, offsets), *location, LOAD_SCALE * observation.has_item

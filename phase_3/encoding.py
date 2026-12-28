"""Rotate observations and action labels together."""
from functools import cache
from math import copysign, sqrt

from brain import Features
from directions import UNDO, Direction
from rules import CENTER, EDGE, LOAD_SCALE, POSITION_SCALE, SIZE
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


@cache
def rotations(obs: Observation) -> int:
    start, end = list_ends(obs)
    for count in range(len(Direction)):
        if is_aligned(start, end):
            return count
        start, end = rotate(start), rotate(end)
    raise ValueError("The endpoints must differ")


def physical(obs: Observation, direction: Direction) -> Direction:
    for _ in range(rotations(obs)):
        direction = UNDO[direction]
    return direction


def oriented(obs: Observation, cell: int) -> int:
    for _ in range(rotations(obs)):
        cell = rotate(cell)
    return cell


def stretch(value: float) -> float:
    return copysign(sqrt(abs(value)), value)


@cache
def encode(observation: Observation) -> Features:
    start, end = list_ends(observation)
    cells = observation.cell, start, end
    pos, a, b = (oriented(observation, c) for c in cells)
    offsets = measure_offset(pos, b) + measure_offset(a, b)
    location = tuple(x * POSITION_SCALE for x in measure_offset(CENTER, pos))
    return *map(stretch, offsets), *location, LOAD_SCALE * observation.has_item

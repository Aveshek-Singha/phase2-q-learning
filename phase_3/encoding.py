"""Turn an observation into numbers for the network.

A trip to A and a trip to B are the same task with swapped ends, so the
network sees where the trip starts and ends instead of the load. It can
then use what it learns on one trip for the other.
"""
from brain import Features
from rules import CENTER, EDGE, SIZE
from shuttle import Observation


def list_ends(observation: Observation) -> tuple[int, int]:
    """Return the location the courier left and the one it heads for."""
    ends = observation.pickup, observation.dropoff
    return ends if observation.has_item else ends[::-1]


def measure_offset(start: int, end: int) -> Features:
    """Distance down and to the right, between -1 and 1."""
    rows = end // SIZE - start // SIZE
    columns = end % SIZE - start % SIZE
    return rows / EDGE, columns / EDGE


def encode(observation: Observation) -> Features:
    """Describe the trip in the same way with and without an item."""
    origin, target = list_ends(observation)
    ahead = measure_offset(observation.cell, target)
    trip = measure_offset(origin, target)
    return *ahead, *trip, *measure_offset(CENTER, observation.cell)

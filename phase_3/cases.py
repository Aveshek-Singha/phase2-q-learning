"""List every possible start of a shuttle run."""
from itertools import permutations, product

from exam import Case, Cases
from rules import CELLS, COURIERS
from shuttle import Layout, Place


def list_layouts() -> tuple[Layout, ...]:
    """A and B are always two different cells."""
    pairs = permutations(range(CELLS), len(Layout._fields))
    return tuple(map(Layout._make, pairs))


def list_cases() -> Cases:
    """Combine every layout with every way to place the couriers."""
    places = tuple(product(Place, repeat=COURIERS))
    return tuple(map(Case._make, product(list_layouts(), places)))

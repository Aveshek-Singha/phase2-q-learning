"""Share courier layouts and routes between the transport tests."""
from functools import partial, reduce
from itertools import product

from journey import Layout, PathState
from tests.constants import CELLS, GRID
from transport import move, reset


def list_layouts() -> tuple[Layout, ...]:
    pairs = product(range(CELLS), repeat=2)
    return tuple(Layout(GRID, *pair) for pair in pairs)


def travel(layout: Layout, actions: tuple[int, ...]) -> PathState:
    return reduce(partial(move, layout), actions, reset(layout))

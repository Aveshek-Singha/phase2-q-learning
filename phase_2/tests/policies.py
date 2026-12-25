"""Script rover policies for tests only. None of them is learned."""
from collections.abc import Callable
from itertools import product

from directions import WAIT
from fleet import Kind, Rover
from rovers import count_states, encode_rover, move_rover
from tests.constants import (
    CELLS, DOWN, EMPTY, FLEET, LEFT, LOADED, RIGHT, UP,
)
from values import Policy

type Picker = Callable[[Rover, bool], int]

AHEAD = {
    (Kind.TYPE_A, EMPTY): RIGHT, (Kind.TYPE_A, LOADED): LEFT,
    (Kind.TYPE_B, EMPTY): DOWN, (Kind.TYPE_B, LOADED): UP,
}
# The cells where a rover turns to go around the lake.
TURNS = {
    Rover(Kind.TYPE_A, 10, EMPTY): UP, Rover(Kind.TYPE_A, 9, EMPTY): DOWN,
    Rover(Kind.TYPE_A, 14, LOADED): UP, Rover(Kind.TYPE_A, 5, LOADED): DOWN,
    Rover(Kind.TYPE_B, 2, EMPTY): LEFT, Rover(Kind.TYPE_B, 21, EMPTY): RIGHT,
    Rover(Kind.TYPE_B, 22, LOADED): LEFT, Rover(Kind.TYPE_B, 1, LOADED): RIGHT,
}
# A needless loop beside the pad of Type A.
LOOP = {
    Rover(Kind.TYPE_A, 10, EMPTY): DOWN, Rover(Kind.TYPE_A, 15, EMPTY): RIGHT,
    Rover(Kind.TYPE_A, 16, EMPTY): UP,
}


def pick_ahead(rover: Rover, is_flooded: bool) -> int:
    """Go straight through the lake whatever its state."""
    return AHEAD[rover.kind, rover.has_sample]


def is_early(rover: Rover, is_flooded: bool) -> bool:
    """Say whether the next step enters the lake in a wrong state."""
    ahead = move_rover(FLEET, rover, pick_ahead(rover, is_flooded))
    is_entry = ahead.end.cell == FLEET.lake
    is_wrong = is_flooded == (rover.kind is Kind.TYPE_A)
    return all((is_entry, is_wrong))


def pick_careful(rover: Rover, is_flooded: bool) -> int:
    """Wait at the shore until the lake suits this type."""
    if is_early(rover, is_flooded):
        return WAIT
    return pick_ahead(rover, is_flooded)


def pick_around(rover: Rover, is_flooded: bool) -> int:
    return TURNS.get(rover, pick_ahead(rover, is_flooded))


def pick_lingering(rover: Rover, is_flooded: bool) -> int:
    """Type A never moves. Type B enters a flooded lake and stays."""
    if rover.kind is Kind.TYPE_A:
        return WAIT
    if rover.cell == FLEET.lake:
        return WAIT
    return pick_careful(rover, is_flooded)


def pick_looping(rover: Rover, is_flooded: bool) -> int:
    """Cross safely, but walk two extra cells on every trip."""
    return LOOP.get(rover, pick_careful(rover, is_flooded))


def list_views() -> tuple[tuple[Rover, bool], ...]:
    """List everything a rover can see."""
    flags = (EMPTY, LOADED)
    rovers = map(Rover._make, product(Kind, range(CELLS), flags))
    return tuple(product(rovers, (False, True)))


def write_policy(pick: Picker) -> Policy:
    """Pick one action for every state, in state index order."""
    actions = {
        encode_rover(FLEET, *view): pick(*view) for view in list_views()
    }
    return tuple(actions[state] for state in sorted(actions))


CARELESS = write_policy(pick_ahead)
CAREFUL = write_policy(pick_careful)
AROUND = write_policy(pick_around)
LINGERING = write_policy(pick_lingering)
LOOPING = write_policy(pick_looping)
IDLE = (WAIT,) * count_states(FLEET)

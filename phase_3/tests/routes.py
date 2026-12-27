"""Share policies written by hand for the layout in scenes.

Couriers with an item always go east. The others go west, apart from
the turns that a test adds. The loop takes them back along the row
below, so nobody meets.
"""
from cases import list_cases
from directions import Direction
from exam import Cases, Policy
from rules import CELLS
from shuttle import Observation
from tests.scenes import EAST, LAYOUT, WEST

type Turns = dict[int, Direction]
LOOP: Turns = {14: Direction.SOUTH, 15: Direction.NORTH}
SAME_ROW: Turns = {}
# A courier at B walks into the wall forever.
STUCK: Turns = {14: Direction.EAST}


def create_half(turns: Turns, usual: Direction, has_item: bool) -> Policy:
    return {
        Observation(cell, *LAYOUT, has_item): turns.get(cell, usual)
        for cell in range(CELLS)
    }


def create_policy(turns: Turns) -> Policy:
    out = create_half({}, EAST, has_item=True)
    return out | create_half(turns, WEST, has_item=False)


def list_known_cases() -> Cases:
    """Keep the 16 starts of the layout that the policies know."""
    return tuple(case for case in list_cases() if case.layout == LAYOUT)

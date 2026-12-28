"""Share policies written by hand for the layout in scenes.

Couriers with an item always go east. The others go west, apart from
the turns that a test adds.
"""
from cases import list_cases
from directions import Direction
from exam import Cases, Policy
from rules import CELLS
from shuttle import Observation
from tests.detours import Turns
from tests.scenes import EAST, LAYOUT, WEST


def create_half(
    turns: Turns, usual: Direction, has_item: bool
) -> dict[Observation, Direction]:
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

"""Find out where an actor fits between the walls."""
from layout import Blueprint
from rules import ACTOR, ORIGIN_LEFT, ORIGIN_TOP, STEP
from shapes import Box, Cell, Point


# Boxes that only share an edge do not overlap.
def has_overlap(first: Box, second: Box) -> bool:
    return all((
        first.left < second.left + second.width,
        second.left < first.left + first.width,
        first.top < second.top + second.height,
        second.top < first.top + first.height,
    ))


def place_actor(cell: Cell) -> Point:
    left = ORIGIN_LEFT + STEP * cell.column
    return Point(left, ORIGIN_TOP + STEP * cell.row)


def list_barriers(blueprint: Blueprint) -> tuple[Box, ...]:
    """Pac-Man cannot pass the gate, so it counts as a wall here."""
    return *blueprint.walls, blueprint.gate


def is_free(point: Point, barriers: tuple[Box, ...]) -> bool:
    actor = Box(point.left, point.top, ACTOR, ACTOR)
    for barrier in barriers:
        if has_overlap(actor, barrier):
            return False
    return True

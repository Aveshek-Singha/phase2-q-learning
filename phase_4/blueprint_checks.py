"""Refuse walls, ghosts and starts that break the rules of the maze."""
from geometry import is_free, list_barriers, place_actor
from ghosts import Ghost, Leg
from layout import Blueprint
from rules import ACTOR, SIDE
from shapes import Box
from validation import require


def check_blueprint(blueprint: Blueprint) -> Blueprint:
    barriers = list_barriers(blueprint)
    check_boxes(barriers)
    check_start(blueprint, barriers)
    check_ghosts(blueprint)
    return blueprint


def check_boxes(boxes: tuple[Box, ...]) -> None:
    sizes = (min(box.width, box.height) for box in boxes)
    require(min(sizes) > 0, "wall size")


def check_start(blueprint: Blueprint, barriers: tuple[Box, ...]) -> None:
    is_inside = all(axis in range(SIDE) for axis in blueprint.start)
    require(is_inside, "start outside the grid")
    has_room = is_free(place_actor(blueprint.start), barriers)
    require(has_room, "start inside a wall")


def check_ghosts(blueprint: Blueprint) -> None:
    require(len(blueprint.ghosts) > 0, "ghosts")
    for ghost in blueprint.ghosts:
        check_ghost(ghost, blueprint.walls)


def check_ghost(ghost: Ghost, walls: tuple[Box, ...]) -> None:
    require(len(ghost.legs) > 0, f"legs of {ghost.name}")
    has_restart = ghost.restart in range(len(ghost.legs))
    require(has_restart, f"restart of {ghost.name}")
    require(is_free(ghost.start, walls), f"start of {ghost.name}")
    require(all(map(is_valid_leg, ghost.legs)), f"leg of {ghost.name}")


def is_valid_leg(leg: Leg) -> bool:
    """A longer step could jump over a wall."""
    distances = abs(leg.right), abs(leg.down)
    is_straight = min(distances) == 0
    return all((is_straight, max(distances) <= ACTOR, leg.repeats >= 0))

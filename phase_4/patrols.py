"""Move the ghosts along their fixed routes like the skeleton does."""
from itertools import accumulate, repeat

from geometry import is_free
from ghosts import Cursor, Ghost, Leg, Patrol, Route, Track
from layout import Blueprint
from shapes import Box, Point


def advance_cursor(ghost: Ghost, cursor: Cursor) -> Cursor:
    if cursor.repeats < ghost.legs[cursor.leg].repeats:
        return Cursor(cursor.leg, cursor.repeats + 1)
    is_last = cursor.leg == len(ghost.legs) - 1
    return Cursor(ghost.restart if is_last else cursor.leg + 1, 0)


def find_leg(ghost: Ghost, cursor: Cursor) -> Leg:
    """The skeleton reads the speed one place ahead of its counter."""
    return ghost.legs[advance_cursor(ghost, cursor).leg]


def move_ghost(point: Point, leg: Leg, walls: tuple[Box, ...]) -> Point:
    """A ghost that would hit a wall stays where it is."""
    target = Point(point.left + leg.right, point.top + leg.down)
    return target if is_free(target, walls) else point


def advance_patrol(patrol: Patrol, route: Route) -> Patrol:
    cursor = advance_cursor(route.ghost, patrol.cursor)
    leg = find_leg(route.ghost, cursor)
    return Patrol(move_ghost(patrol.point, leg, route.walls), cursor)


def trace_ghost(route: Route, ticks: int) -> Track:
    first = Patrol(route.ghost.start, Cursor(0, 0))
    routes = repeat(route, ticks)
    patrols = accumulate(routes, advance_patrol, initial=first)
    return tuple(patrol.point for patrol in patrols)


def trace_ghosts(blueprint: Blueprint, ticks: int) -> tuple[Track, ...]:
    """The routes never react to Pac-Man, so they can be known ahead."""
    routes = (Route(ghost, blueprint.walls) for ghost in blueprint.ghosts)
    return tuple(trace_ghost(route, ticks) for route in routes)

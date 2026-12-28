"""The fixed route of a ghost and its place on that route."""
from typing import NamedTuple

from shapes import Box, Point


class Leg(NamedTuple):
    """The pixels of one tick and how often the leg repeats them."""

    right: int
    down: int
    repeats: int


class Ghost(NamedTuple):
    """After the last leg the route goes on with the restart leg."""

    name: str
    start: Point
    restart: int
    legs: tuple[Leg, ...]


class Cursor(NamedTuple):
    """The current leg and how often it was repeated so far."""

    leg: int
    repeats: int


class Patrol(NamedTuple):
    point: Point
    cursor: Cursor


class Route(NamedTuple):
    """Only walls stop a ghost. It passes the gate."""

    ghost: Ghost
    walls: tuple[Box, ...]


# The place of a ghost at every tick, from tick 0.
type Track = tuple[Point, ...]

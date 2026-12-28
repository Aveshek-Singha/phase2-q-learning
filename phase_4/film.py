"""The pictures of a game, without any drawing."""
from collections.abc import Iterable
from typing import NamedTuple

from layout import Blueprint
from shapes import Cell
from world import Turn


class Place(NamedTuple):
    """The center of an actor in pixels."""

    left: float
    top: float


class Step(NamedTuple):
    """Two turns that follow each other."""

    before: Turn
    after: Turn


class Plan(NamedTuple):
    """What stays the same during a tick. The way ends at the food."""

    caption: str
    food: frozenset[Cell]
    way: tuple[Cell, ...]


class Frame(NamedTuple):
    """One picture. Pac-Man is the first actor, the ghosts follow."""

    plan: Plan
    actors: tuple[Place, ...]


class Film(NamedTuple):
    blueprint: Blueprint
    frames: Iterable[Frame]


class ScreenError(RuntimeError):
    """This computer cannot open a window."""

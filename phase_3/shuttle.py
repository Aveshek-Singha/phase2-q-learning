"""Describe the couriers, their moves and the shared grid."""
from enum import StrEnum
from typing import NamedTuple

from directions import Direction


class Place(StrEnum):
    """Every courier starts at one of the two locations."""

    PICKUP = "A"
    DROPOFF = "B"


class Layout(NamedTuple):
    """The cells of location A and location B."""

    pickup: int
    dropoff: int


class Courier(NamedTuple):
    """With an item it heads for B. Without one it heads for A."""

    cell: int
    has_item: bool


type Couriers = tuple[Courier, ...]
type Places = tuple[Place, ...]
# A courier carries an item or not.
LOADS = False, True
# The numbers of some couriers.
type Ids = tuple[int, ...]
type Scores = tuple[int, ...]


class World(NamedTuple):
    layout: Layout
    couriers: Couriers


class Observation(NamedTuple):
    """All that one courier sees. The other couriers are not part."""

    cell: int
    pickup: int
    dropoff: int
    has_item: bool


class Action(NamedTuple):
    mover: int
    direction: Direction


class Move(NamedTuple):
    """The number of one courier and its state before and after."""

    mover: int
    start: Courier
    end: Courier


class Step(NamedTuple):
    """One move, the couriers it hit and the new world."""

    move: Move
    hits: Ids
    world: World


class Turn(NamedTuple):
    """One move, the couriers it hit, all rewards and the new world."""

    move: Move
    hits: Ids
    rewards: Scores
    world: World

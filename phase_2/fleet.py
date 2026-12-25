"""Describe the rovers, their moves and the shared lake."""
from enum import IntEnum, StrEnum
from random import Random
from typing import NamedTuple

from settings import Rovers

# A yes or no value takes this many state numbers.
FLAG_VALUES = 2
# Whether a rover has a sample before and after its move.
PICKUP, DELIVERY = (False, True), (True, False)


class Kind(IntEnum):
    """The number picks the landing pad and sampling site."""

    TYPE_A = 0
    TYPE_B = 1


class Stream(StrEnum):
    WATER = "water"
    LAUNCH = "launch"
    EXPLORE = "explore"


class Rover(NamedTuple):
    kind: Kind
    cell: int
    has_sample: bool


class Move(NamedTuple):
    """One action of a rover, with the rover before and after it."""

    start: Rover
    action: int
    end: Rover


class Conditions(NamedTuple):
    """The lake while the moves happen, before it may flip."""

    is_flooded: bool
    has_collision: bool


class Harm(NamedTuple):
    """Each kind of harm to one rover is charged once per step."""

    has_collision: bool
    has_water: bool


class Event(NamedTuple):
    move: Move
    harm: Harm
    reward: int


# A rover that waits for its launch has no move and no event.
type Moves = tuple[Move | None, ...]
type Events = tuple[Event | None, ...]
type Actions = tuple[int, ...]


class Slot(NamedTuple):
    """Delay counts the steps left before the rover may act."""

    rover: Rover
    delay: int


type Slots = tuple[Slot, ...]


class World(NamedTuple):
    is_flooded: bool
    slots: Slots


class Turn(NamedTuple):
    """Events of one step and the world that follows it."""

    events: Events
    world: World


class Mission(NamedTuple):
    """Settings and the seeded generators of the environment."""

    lake: Rovers
    water: Random
    launch: Random

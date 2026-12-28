"""Immutable records and labels for the joint evaluation."""
from typing import NamedTuple

from rules import COURIERS
from shuttle import World

ALL_STARTS = "all"


class Return(NamedTuple):
    moves: int = 0
    legs: int = 0


class Team(NamedTuple):
    world: World
    trips: tuple[Return, ...] = (Return(),) * COURIERS
    has_collided: bool = False


type Teams = tuple[Team, ...]


class TeamRow(NamedTuple):
    seed: int
    start: str
    cases: int
    passed: int
    quick: int
    collided: int
    late: int
    maximum: int

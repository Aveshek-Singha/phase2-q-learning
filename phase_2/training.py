"""Describe the rover learning rule, its updates and the record."""
from enum import StrEnum
from random import Random
from typing import NamedTuple

from fleet import Mission, Turn, World
from settings import Rovers
from values import Policy, Table

FULL_EXPLORATION = 1.0
LOG_FORMAT = "%(asctime)s [%(levelname)s] %(name)s: %(message)s"


class Method(StrEnum):
    """Sampled updates use the lake state that followed the step.

    Expected updates weigh both states by the known flip chance.
    """

    SAMPLED = "sampled"
    EXPECTED = "expected"


class Rule(NamedTuple):
    lake: Rovers
    method: Method


class Experience(NamedTuple):
    """One step and the lake state in which the rovers acted."""

    is_flooded: bool
    turn: Turn


class Backup(NamedTuple):
    """The values shared by all updates of one step.

    Flood chance is the weight of a flooded lake in the next state.
    """

    lake: Rovers
    table: Table
    is_flooded: bool
    flood_chance: float


class Change(NamedTuple):
    state: int
    action: int
    value: float


type Changes = tuple[Change, ...]


class Counts(NamedTuple):
    """Collisions count steps. Hits and soaked count rovers."""

    reward: int = 0
    moves: int = 0
    deliveries_a: int = 0
    deliveries_b: int = 0
    collisions: int = 0
    hits: int = 0
    soaked: int = 0


class Sample(NamedTuple):
    """Training since the last sample and the policy reached."""

    window: int
    chance: float
    counts: Counts
    policy: Policy


class Coach(NamedTuple):
    """One training run. Chance is the current exploration rate."""

    mission: Mission
    method: Method
    explore: Random
    chance: float


class Learner(NamedTuple):
    """The learned table, the current world and the open counts."""

    table: Table
    world: World
    counts: Counts


class Record(NamedTuple):
    learner: Learner
    samples: tuple[Sample, ...]

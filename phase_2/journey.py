"""Describe courier tasks, the paths taken and the training record."""
from random import Random
from typing import NamedTuple

from settings import Transport
from values import Table


class Layout(NamedTuple):
    """The board sets the size, goal and rewards of the task."""

    board: Transport
    item: int
    start: int


class PathState(NamedTuple):
    """Pickup is the step that collected the item, or None before it."""

    cells: tuple[int, ...]
    pickup: int | None
    reward: int


class Trip(NamedTuple):
    layout: Layout
    path: PathState


class Session(NamedTuple):
    """Settings and the seeded generator of one training run."""

    board: Transport
    rng: Random


class Lesson(NamedTuple):
    """One episode. Chance is its exploration rate."""

    layout: Layout
    rng: Random
    chance: float


class Student(NamedTuple):
    table: Table
    path: PathState


class Check(NamedTuple):
    """Results of a frozen policy after this many training episodes."""

    episode: int
    trips: tuple[Trip, ...]


class Progress(NamedTuple):
    table: Table
    trips: tuple[Trip, ...]
    checks: tuple[Check, ...]


class Summary(NamedTuple):
    """Extra steps compare deliveries with their shortest routes."""

    episodes: int
    cases: int
    delivered: int
    worst_steps: int
    extra_steps: int

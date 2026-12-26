"""Describe the data that the rover charts show."""
from typing import NamedTuple

from fleet import Kind, Move
from settings import Rovers
from training import Sample

type Samples = tuple[Sample, ...]


class Mark(NamedTuple):
    shape: str
    color: str
    label: str


class Rate(NamedTuple):
    """Means per window since the sample before."""

    window: int
    reward: float
    collisions: float
    chance: float


type Rates = tuple[Rate, ...]


class Usage(NamedTuple):
    """Entries of one rover type in all test runs, by lake state."""

    dry: int
    flooded: int


class Reading(NamedTuple):
    """How the policy saved at this window used the lake in a test."""

    window: int
    usages: tuple[Usage, ...]


type Readings = tuple[Reading, ...]


class Curves(NamedTuple):
    rates: Rates
    readings: Readings


class CurveRow(NamedTuple):
    """One line of the table behind the curves."""

    window: int
    reward: float
    collisions: float
    chance: float
    dry_a: int
    flooded_a: int
    dry_b: int
    flooded_b: int


class Panel(NamedTuple):
    kind: Kind
    is_flooded: bool


class Map(NamedTuple):
    """The moves of one type while the lake is in one state."""

    lake: Rovers
    panel: Panel
    moves: tuple[Move, ...]


class Arrow(NamedTuple):
    """Where an arrow starts and how far it goes, in cells."""

    column: float
    row: float
    right: float
    down: float


class Grid(NamedTuple):
    """Both methods share one grid, also where every run failed.

    Discounts run along the horizontal axis and seeds upwards.
    """

    gammas: tuple[float, ...]
    seeds: tuple[int, ...]

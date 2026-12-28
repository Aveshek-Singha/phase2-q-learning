"""Describe the test of the trained couriers and its results."""
from collections.abc import Mapping
from typing import NamedTuple

from directions import Direction
from shuttle import Layout, Observation, Place, Places, World
from training import History

# The direction that the trained network prefers in every situation.
type Policy = Mapping[Observation, Direction]
# Each seed gives other turn orders. Training never uses them.
SEEDS = 501, 502, 503
# The test measures the round trip of this courier.
MEASURED = 0
# One leg ends at A and one at B, so the courier is back at its start.
LEGS = 2


class EvaluationError(RuntimeError):
    """The trained couriers did not reach the target."""


class Case(NamedTuple):
    """One of all possible starts."""

    layout: Layout
    places: Places


class Trip(NamedTuple):
    """Totals until the measured courier is back or a collision occurs.

    Moves and legs belong to the measured courier. Steps and collisions
    cover all four.
    """

    moves: int = 0
    steps: int = 0
    legs: int = 0
    collisions: int = 0


class Journey(NamedTuple):
    """The state between two turns of a test."""

    world: World
    trip: Trip


class Score(NamedTuple):
    """How many of the cases ended in which way.

    Passed trips had no collision and at most 25 moves. Quick ones had
    fewer. Shared ones passed even if the steps of all couriers count.
    Late ones had no collision but were not back after 25 moves.
    """

    cases: int
    passed: int
    quick: int
    shared: int
    collided: int
    late: int


class Outcome(NamedTuple):
    """The score of one seed and one start of the measured courier."""

    seed: int
    place: Place
    score: Score


type Cases = tuple[Case, ...]
type Trips = tuple[Trip, ...]
type Outcomes = tuple[Outcome, ...]


class Exam(NamedTuple):
    """All scores and the totals and the time of the training."""

    outcomes: Outcomes
    history: History
    seconds: float


class Points(NamedTuple):
    """Performance points for the couriers and for their training."""

    share: int
    collisions: int

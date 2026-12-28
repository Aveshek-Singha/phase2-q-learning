"""Describe the comparison of two discounts."""
from typing import NamedTuple

# The advised value comes first and wins a complete tie.
GAMMAS = 0.9, 0.8
# The final run uses the seed in config.json, which is not among these.
TRAINING_SEEDS = 101, 102, 103
# More runs at once would slow each other down up to the time limit.
WORKERS = 2


class ComparisonError(RuntimeError):
    """No discount reached the target with every seed."""


class Job(NamedTuple):
    """One training run of the comparison."""

    gamma: float
    seed: int


class JobRow(NamedTuple):
    """The totals of one training and its test from location B.

    The test part belongs to the turn order with the fewest passes.
    """

    gamma: float
    seed: int
    steps: int
    training_collisions: int
    deliveries: int
    seconds: float
    cases: int
    passed: int
    collided: int
    late: int


type Jobs = tuple[Job, ...]
type JobRows = tuple[JobRow, ...]


class Rank(NamedTuple):
    """How good a discount is. The first field outweighs the second."""

    fewest_passed: int
    saved_collisions: int

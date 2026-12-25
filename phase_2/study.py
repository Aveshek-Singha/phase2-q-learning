"""Describe the comparison of learning methods and discounts."""
from typing import NamedTuple

from training import Method


class ComparisonError(ValueError):
    """The results are incomplete or no candidate is good enough."""


class Candidate(NamedTuple):
    """One combination of settings to compare."""

    method: Method
    gamma: float


type Candidates = tuple[Candidate, ...]


class Job(NamedTuple):
    """One training run of a candidate."""

    candidate: Candidate
    seed: int
    windows: int


type Jobs = tuple[Job, ...]


class JobResult(NamedTuple):
    """How the policies of one training run did in the short test.

    The first two values describe the last policy. Trips are those of
    the type that crossed the lake less often. A failed policy has none.
    Passed checks count the policies saved during the run that passed.
    """

    job: Job
    is_passed: bool
    trips: int
    passed_checks: int


type JobResults = tuple[JobResult, ...]


class Rank(NamedTuple):
    """Sums over all seeds. An earlier field outweighs later ones."""

    passed_seeds: int
    trips: int
    passed_checks: int

"""Describe the comparison of learning methods and discounts."""
from collections.abc import Callable
from typing import NamedTuple

from training import Method

# How many runs train at once. The results do not depend on it.
WORKERS = 3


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


class Faults(NamedTuple):
    """What the last policy did wrong.

    The exact check finds wrong and stuck views. The others are sums
    over the test runs. A detour is a trip that avoided the lake. Extra
    cells are those beyond the shortest route.
    """

    wrong_views: int
    stuck_views: int
    collisions: int
    detours: int
    extra_cells: int


class JobResult(NamedTuple):
    """How the policies of one training run did in the test.

    Trips are those of the type that crossed the lake less often. A
    failed policy has none. Passed checks count the tested policies that
    passed. All other values describe the last policy.
    """

    job: Job
    is_passed: bool
    trips: int
    passed_checks: int
    faults: Faults


type JobResults = tuple[JobResult, ...]
type Work = Callable[[Job], JobResult]


class JobRow(NamedTuple):
    """One line of a saved table of results."""

    method: Method
    gamma: float
    seed: int
    windows: int
    is_passed: bool
    trips: int
    passed_checks: int
    wrong_views: int
    stuck_views: int
    collisions: int
    detours: int
    extra_cells: int


class Rank(NamedTuple):
    """Sums over all seeds. An earlier field outweighs later ones."""

    passed_seeds: int
    trips: int
    passed_checks: int

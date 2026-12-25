"""Describe the results of testing one frozen rover policy."""
from typing import NamedTuple

from proof import Proof
from survey import Case


class EvaluationError(RuntimeError):
    """The policy did not solve the task."""


class Score(NamedTuple):
    """One test run in numbers.

    Wrong counts the steps a type ended in the lake in the state of the
    other type. Crossings, detours and distance cover finished trips.
    Extra is the distance beyond the shortest routes. Waits cover all
    steps, also those of a trip still open at the end.
    """

    wrong_a: int
    wrong_b: int
    collisions: int
    soaked: int
    crossings_a: int
    crossings_b: int
    detours: int
    distance: int
    extra: int
    waits: int


class Outcome(NamedTuple):
    case: Case
    score: Score


type Outcomes = tuple[Outcome, ...]


class Exam(NamedTuple):
    """The exact check, the deciding runs and the reported runs.

    Diagnostics use other flip chances and never decide the verdict.
    """

    proofs: tuple[Proof, ...]
    outcomes: Outcomes
    diagnostics: Outcomes


# A trip goes out to the site and back to the pad.
LEGS = 2

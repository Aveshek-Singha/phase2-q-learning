"""Name the files and tables saved after a training run."""
from enum import StrEnum
from typing import NamedTuple

from journey import Summary
from settings import ROOT, Transport

OUTPUTS = ROOT.parent / "outputs" / ROOT.name
PATH_SEPARATOR = " "


class Artifact(StrEnum):
    EPISODES = "episodes.csv"
    CASES = "cases.csv"
    CHECKS = "checks.csv"
    SUMMARY = "summary.json"
    Q_TABLE = "q_table.npy"
    LEARNING = "learning.png"
    ROUTES = "routes.png"


class TripRow(NamedTuple):
    """One training episode or test case. Path lists visited cells."""

    number: int
    start: int
    item: int
    steps: int
    shortest: int
    reward: int
    pickup_step: int | None
    is_delivered: bool
    path: str


class Report(NamedTuple):
    """Distinct cells leave out cases where places overlap."""

    board: Transport
    all_cases: Summary
    distinct_cells: Summary


type Record = TripRow | Summary
type Results = tuple[Summary, ...]

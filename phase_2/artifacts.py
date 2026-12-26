"""Name the files and tables saved after training."""
from enum import StrEnum
from typing import NamedTuple

from matplotlib.figure import Figure

from chart_data import CurveRow
from journey import Summary
from settings import ROOT, Transport
from study import JobRow

OUTPUTS = ROOT.parent / "outputs" / ROOT.name
# The recorded comparison of rover settings, kept in the repository.
RESULTS = ROOT / "results"
PATH_SEPARATOR = " "
# How the tables write a yes or no value.
FLAGS = {"True": True, "False": False}


class Artifact(StrEnum):
    EPISODES = "episodes.csv"
    CASES = "cases.csv"
    CHECKS = "checks.csv"
    SUMMARY = "summary.json"
    Q_TABLE = "q_table.npy"
    LEARNING = "learning.png"
    ROUTES = "routes.png"


class StudyFile(StrEnum):
    """The files saved by the comparison of rover settings."""

    SETTINGS = "settings.json"
    COMPARISON = "comparison.csv"
    CONFIRMATION = "confirmation.csv"


class RoverFile(StrEnum):
    """The charts of the rovers and the table behind the curves."""

    CURVES = "rover_curves.csv"
    TRAINING = "rover_training.png"
    ENTRIES = "lake_entries.png"
    MOVES = "learned_moves.png"
    COMPARISON = "discounts.png"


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


type Record = TripRow | Summary | JobRow | CurveRow
type Charts = dict[RoverFile, Figure]
type Results = tuple[Summary, ...]

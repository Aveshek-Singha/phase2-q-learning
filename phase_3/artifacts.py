"""Name the files and tables saved after training and testing."""
from enum import StrEnum
from typing import NamedTuple

from rules import ROOT
from shuttle import Place
from study import JobRow
from training import Tally

OUTPUTS = ROOT.parent / "outputs" / ROOT.name
# The recorded runs, kept in the repository.
COMPARISON_RUN = ROOT / "results" / "comparison"
FINAL_RUN = ROOT / "results" / "final"
# Charts of the saved notebook, for the README.
PICTURES = ROOT / "results" / "notebook"


class Artifact(StrEnum):
    SETTINGS = "settings.json"
    TRAINING = "training.csv"
    SCORES = "scores.csv"
    TEAM_SCORES = "team_scores.csv"
    SUMMARY = "summary.json"
    COMPARISON = "comparison.csv"


class ScoreRow(NamedTuple):
    """The score of one turn order and one start, as a table row."""

    seed: int
    start: Place
    cases: int
    passed: int
    quick: int
    shared: int
    collided: int
    late: int


class Summary(NamedTuple):
    """The verdict and the points of one run."""

    is_passed: bool
    seconds: float
    share_points: int
    collision_points: int


type Row = Tally | ScoreRow | JobRow

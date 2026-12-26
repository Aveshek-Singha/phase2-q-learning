"""Find the recorded runs that are kept in the repository."""
from itertools import filterfalse
from pathlib import Path

from artifacts import RESULTS, Artifact, RoverFile, StudyFile

COURIER_RUN = RESULTS / "courier"
ROVER_RUN = RESULTS / "rovers"
COURIER_TEXTS = (Artifact.CASES, Artifact.CHECKS, Artifact.SUMMARY)
KEPT = {
    COURIER_RUN: {*COURIER_TEXTS, Artifact.LEARNING, Artifact.ROUTES},
    ROVER_RUN: {*RoverFile, StudyFile.SETTINGS},
}
CHART_ENDING = ".png"


def is_chart(path: Path) -> bool:
    return path.suffix == CHART_ENDING


def list_texts() -> tuple[Path, ...]:
    """Charts are the only recorded files without lines."""
    files = (path for path in RESULTS.rglob("*") if path.is_file())
    return tuple(filterfalse(is_chart, files))

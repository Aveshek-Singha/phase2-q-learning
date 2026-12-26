"""Find the recorded runs that are kept in the repository."""
from pathlib import Path

from artifacts import RESULTS, Artifact, RoverFile, StudyFile

COURIER_RUN = RESULTS / "courier"
ROVER_RUN = RESULTS / "rovers"
TEST_LOG = RESULTS / "rover_test.txt"
COURIER_TEXTS = (Artifact.CASES, Artifact.CHECKS, Artifact.SUMMARY)
KEPT = {
    COURIER_RUN: {*COURIER_TEXTS, Artifact.LEARNING, Artifact.ROUTES},
    ROVER_RUN: {*RoverFile, StudyFile.SETTINGS},
}
CHART_ENDING = ".png"


def list_texts() -> tuple[Path, ...]:
    """Charts are the only recorded files without lines."""
    files = (path for path in RESULTS.rglob("*") if path.is_file())
    return tuple(path for path in files if path.suffix != CHART_ENDING)

"""Save the settings, the training and the scores of one run."""
import logging
from pathlib import Path
from uuid import uuid4

from artifacts import OUTPUTS, Artifact, ScoreRow, Summary
from exam import Exam, Outcome
from files import write_json, write_table
from settings import Settings
from verdict import count_points, has_passed


def get_run_folder() -> Path:
    return OUTPUTS / uuid4().hex


def create_folder(settings: Settings, folder: Path) -> None:
    """Refuse an existing folder, so no result is ever replaced."""
    folder.mkdir(parents=True)
    sections = (section._asdict() for section in settings)
    names = zip(Settings._fields, sections, strict=True)
    write_json(folder / Artifact.SETTINGS, dict(names))
    logging.getLogger(__name__).info("Results go to %s", folder)


def create_score_row(outcome: Outcome) -> ScoreRow:
    return ScoreRow(outcome.seed, outcome.place, *outcome.score)


def round_seconds(exam: Exam) -> float:
    """One decimal is enough for the saved files."""
    return round(exam.seconds, 1)


def create_summary(exam: Exam) -> Summary:
    return Summary(has_passed(exam), round_seconds(exam), *count_points(exam))


def save_exam(folder: Path, exam: Exam) -> None:
    """The table of the training has one line for every run."""
    scores = tuple(map(create_score_row, exam.outcomes))
    write_table(folder / Artifact.TRAINING, exam.history)
    write_table(folder / Artifact.SCORES, scores)
    summary = create_summary(exam)._asdict()
    write_json(folder / Artifact.SUMMARY, summary)

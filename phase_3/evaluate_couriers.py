"""Train the couriers from random weights, then test every start.

Running this file saves the results in a new folder. It fails unless
the couriers reach the target within the training limits.
"""
import logging
from pathlib import Path

from torch import set_num_threads

from cases import list_cases
from configuration import SETTINGS
from evidence import create_folder, get_run_folder, save_exam
from exam import Cases, EvaluationError, Exam, Outcome
from policy import freeze
from scores import examine
from settings import Settings
from train_couriers import train
from training import LOG_FORMAT, THREADS
from verdict import calculate_share, count_points, has_passed

LOGGER = logging.getLogger(__name__)


def log_outcome(outcome: Outcome) -> None:
    seed, place, score = outcome
    share = calculate_share(score.passed, score.cases)
    text = "seed %d, start at %s: %.1f%% passed, %s"
    LOGGER.info(text, seed, place, 100 * share, score)


def log_exam(exam: Exam) -> None:
    for outcome in exam.outcomes:
        log_outcome(outcome)
    LOGGER.info("%.0f seconds, %s", exam.seconds, exam.history[-1])
    LOGGER.info("%s", count_points(exam))


def report_verdict(exam: Exam) -> None:
    if has_passed(exam):
        LOGGER.info("The couriers passed")
        return
    raise EvaluationError("The couriers missed the target or a limit")


def evaluate_couriers(settings: Settings, cases: Cases) -> Exam:
    record = train(settings)
    outcomes = examine(freeze(record.network), cases)
    return Exam(outcomes, record.history, record.seconds)


def record_run(settings: Settings, cases: Cases, folder: Path) -> None:
    """Save the results before the verdict, also those of a failure."""
    create_folder(settings, folder)
    exam = evaluate_couriers(settings, cases)
    save_exam(folder, exam)
    log_exam(exam)
    report_verdict(exam)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format=LOG_FORMAT)
    set_num_threads(THREADS)
    record_run(SETTINGS, list_cases(), get_run_folder())

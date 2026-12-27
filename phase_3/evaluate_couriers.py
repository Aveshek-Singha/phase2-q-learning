"""Train the couriers from random weights, then test every start.

Running this file logs every score and fails unless the couriers reach
the target within the training limits.
"""
import logging

from torch import set_num_threads

from cases import list_cases
from configuration import SETTINGS
from exam import Cases, EvaluationError, Exam, Outcome
from policy import freeze
from scores import examine
from settings import Settings
from train_couriers import train
from training import LOG_FORMAT, THREADS
from verdict import count_points, has_passed

LOGGER = logging.getLogger(__name__)


def log_outcome(outcome: Outcome) -> None:
    seed, place, score = outcome
    share = score.passed / score.cases
    text = "seed %d, start at %s: %.1f%% passed, %s"
    LOGGER.info(text, seed, place, 100 * share, score)


def log_exam(exam: Exam) -> None:
    for outcome in exam.outcomes:
        log_outcome(outcome)
    LOGGER.info("%.0f seconds, %s", exam.seconds, exam.tally)
    LOGGER.info("%s", count_points(exam))


def report_verdict(exam: Exam) -> None:
    if has_passed(exam):
        LOGGER.info("The couriers passed")
        return
    raise EvaluationError("The couriers missed the target or a limit")


def evaluate_couriers(settings: Settings, cases: Cases) -> Exam:
    record = train(settings)
    outcomes = examine(freeze(record.network), cases)
    exam = Exam(outcomes, record.history[-1], record.seconds)
    log_exam(exam)
    report_verdict(exam)
    return exam


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format=LOG_FORMAT)
    set_num_threads(THREADS)
    evaluate_couriers(SETTINGS, list_cases())

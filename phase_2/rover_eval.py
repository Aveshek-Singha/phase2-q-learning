"""Train both rover types, then test the frozen policy.

Running this file prints every result and fails unless the policy
passes the exact check and every deciding run.
"""
import logging
from functools import partial
from itertools import product

from configuration import LAKE, TESTS
from exam import EvaluationError, Exam, Outcome
from fleet import Kind
from proof import LAKE_STATES
from settings import Evaluation, Rovers
from simulate import simulate
from survey import Case
from train_rovers import learn_rovers
from training import LOG_FORMAT, Method
from values import Policy
from verdict import create_score, has_passed
from verify_policy import verify_policy


def list_cases(tests: Evaluation, flip: float) -> tuple[Case, ...]:
    """Test every seed from a dry and from a flooded start."""
    starts = product(tests.seeds, LAKE_STATES)
    return tuple(Case(*start, flip, tests.ticks) for start in starts)


def list_diagnostics(tests: Evaluation) -> tuple[Case, ...]:
    """Use flip chances that the rovers never met in training."""
    groups = (list_cases(tests, flip) for flip in tests.diagnostics)
    return tuple(case for group in groups for case in group)


def run_case(lake: Rovers, policy: Policy, case: Case) -> Outcome:
    survey = simulate(lake, policy, case)
    return Outcome(case, create_score(lake, survey))


def examine(lake: Rovers, tests: Evaluation, policy: Policy) -> Exam:
    """Decide with the flip chance of training."""
    proofs = verify_policy(lake, policy)
    run = partial(run_case, lake, policy)
    outcomes = tuple(map(run, list_cases(tests, lake.flip)))
    return Exam(proofs, outcomes, tuple(map(run, list_diagnostics(tests))))


def log_exam(exam: Exam) -> None:
    logger = logging.getLogger(__name__)
    for kind, proof in zip(Kind, exam.proofs, strict=True):
        logger.info("%s, %s", kind.name, proof)
    for outcome in exam.outcomes + exam.diagnostics:
        logger.info("%s, %s", *outcome)


def report_verdict(exam: Exam, min_trips: int) -> None:
    if has_passed(exam, min_trips):
        logging.getLogger(__name__).info("The rover policy passed")
        return
    raise EvaluationError("The rover policy failed the evaluation")


def evaluate_rovers(lake: Rovers, tests: Evaluation) -> Exam:
    """Test only the last policy of one training run."""
    record = learn_rovers(lake, Method.EXPECTED)
    exam = examine(lake, tests, record.samples[-1].policy)
    log_exam(exam)
    report_verdict(exam, tests.min_trips)
    return exam


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format=LOG_FORMAT)
    evaluate_rovers(LAKE, TESTS)

"""Check the whole evaluation with scripted and learned policies."""
from functools import lru_cache
from logging import INFO
from unittest import TestCase

from exam import EvaluationError, Exam
from rover_eval import (
    evaluate_rovers, examine, log_exam, report_verdict,
)
from settings import Evaluation
from simulate import simulate
from survey import Case
from tests.constants import FLEET
from tests.policies import (
    AROUND, CAREFUL, CARELESS, IDLE, LINGERING, LOOPING,
)
from values import Policy
from verdict import create_score, has_passed
from verify_policy import verify_policy

TESTS = Evaluation(
    seeds=(503, 509), ticks=300, progress_seed=307, progress_ticks=100,
    diagnostics=(0, 1), min_trips=2,
)
# A short lesson that is long enough to learn the task.
LESSON = FLEET._replace(
    window=50, windows=300, interval=150, decay=0.7, floor=0.02,
    alpha=0.1, gamma=0.9,
)
BAD = (IDLE, CARELESS, AROUND, LINGERING, LOOPING)
NAMES = ("TYPE_A", "TYPE_B")
STARTS = ((503, False), (503, True), (509, False), (509, True))


@lru_cache(maxsize=8)
def run_exam(policy: Policy) -> Exam:
    return examine(FLEET, TESTS, policy)


class Cases(TestCase):
    def test_every_seed_starts_dry_and_flooded(self) -> None:
        cases = tuple(row.case for row in run_exam(CAREFUL).outcomes)
        starts = tuple((case.seed, case.is_flooded) for case in cases)
        self.assertEqual(starts, STARTS)
        conditions = {(case.flip, case.ticks) for case in cases}
        self.assertEqual(conditions, {(FLEET.flip, TESTS.ticks)})

    def test_diagnostics_repeat_the_cases_with_other_flips(self) -> None:
        cases = tuple(row.case for row in run_exam(CAREFUL).diagnostics)
        expected = tuple(
            Case(*start, flip, TESTS.ticks)
            for flip in TESTS.diagnostics for start in STARTS
        )
        self.assertEqual(cases, expected)

    def test_scores_belong_to_their_cases(self) -> None:
        exam = run_exam(CARELESS)
        for case, score in exam.outcomes + exam.diagnostics:
            survey = simulate(FLEET, CARELESS, case)
            self.assertEqual(score, create_score(FLEET, survey))

    def test_exam_keeps_the_exact_check_of_both_types(self) -> None:
        proofs = verify_policy(FLEET, LINGERING)
        self.assertEqual(run_exam(LINGERING).proofs, proofs)


class Verdicts(TestCase):
    def test_careful_policy_passes_with_enough_trips(self) -> None:
        with self.assertLogs("rover_eval", level=INFO) as logs:
            report_verdict(run_exam(CAREFUL), TESTS.min_trips)
        self.assertIn("passed", logs.output[-1])
        with self.assertRaises(EvaluationError):
            report_verdict(run_exam(CAREFUL), min_trips=1000)

    def test_bad_policies_fail(self) -> None:
        for policy in BAD:
            with self.assertRaisesRegex(EvaluationError, "failed"):
                report_verdict(run_exam(policy), TESTS.min_trips)


class Logs(TestCase):
    def test_log_shows_each_proof_and_every_run(self) -> None:
        exam = run_exam(LINGERING)
        with self.assertLogs("rover_eval", level=INFO) as logs:
            log_exam(exam)
        rows = (*zip(NAMES, exam.proofs), *exam.outcomes, *exam.diagnostics)
        lines = tuple(f"INFO:rover_eval:{key}, {row}" for key, row in rows)
        self.assertEqual(tuple(logs.output), lines)


class Learned(TestCase):
    def test_learned_policy_passes(self) -> None:
        with self.assertLogs("rover_eval", level=INFO) as logs:
            exam = evaluate_rovers(LESSON, TESTS)
        self.assertTrue(has_passed(exam, TESTS.min_trips))
        self.assertEqual(len(logs.output), 2 + 12 + 1)

    def test_untrained_policy_fails(self) -> None:
        with self.assertRaisesRegex(EvaluationError, "failed"):
            evaluate_rovers(LESSON._replace(windows=1), TESTS)

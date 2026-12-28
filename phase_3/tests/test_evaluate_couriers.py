"""Check the whole test on a small scale."""
from contextlib import AbstractContextManager
from logging import INFO
from unittest import TestCase
from unittest.mock import patch

from artifacts import Artifact
from configuration import load_settings
from evaluate_couriers import (
    evaluate_couriers, log_exam, record_run, report_verdict,
)
from exam import EvaluationError
from tests.detours import LOOP, STUCK, Turns
from tests.exams import create_exam
from tests.folders import FolderCase
from tests.practice import create_short
from tests.routes import create_policy, list_known_cases

SETTINGS = create_short().settings


def replace_policy(turns: Turns) -> AbstractContextManager[object]:
    """Test a policy written by hand instead of the trained one."""
    policy = create_policy(turns)
    return patch("evaluate_couriers.freeze", return_value=policy)


class Evaluation(TestCase):
    def test_result_joins_the_scores_and_the_training(self) -> None:
        with replace_policy(LOOP):
            exam = evaluate_couriers(SETTINGS, list_known_cases())
        self.assertEqual({item.score.passed for item in exam.outcomes}, {8})
        steps = [tally.steps for tally in exam.history]
        self.assertEqual(steps, [0, 12, 24, 36, 40])
        self.assertGreater(exam.seconds, 0)

    def test_untrained_couriers_fail(self) -> None:
        """Forty steps are too few, so a pass would be a mistake."""
        exam = evaluate_couriers(SETTINGS, list_known_cases())
        with self.assertRaises(EvaluationError):
            report_verdict(exam)


class Recording(FolderCase):
    def test_scores_reach_the_log(self) -> None:
        with self.assertLogs("evaluate_couriers", level=INFO) as logs:
            with replace_policy(LOOP):
                record_run(SETTINGS, list_known_cases(), self.folder)
        self.assertEqual(len(logs.output), 9)

    def test_weak_policy_is_saved_before_the_error(self) -> None:
        with self.assertRaisesRegex(EvaluationError, "missed the target"):
            with replace_policy(STUCK):
                record_run(SETTINGS, list_known_cases(), self.folder)
        self.assertTrue((self.folder / Artifact.SCORES).exists())
        saved = load_settings(self.folder / Artifact.SETTINGS)
        self.assertEqual(saved, SETTINGS)


class Log(TestCase):
    def setUp(self) -> None:
        with self.assertLogs("evaluate_couriers", level=INFO) as logs:
            log_exam(create_exam(90, 76))
            report_verdict(create_exam(90))
        self.lines = logs.output

    def test_every_score_has_a_line(self) -> None:
        first, second, *_ = self.lines
        self.assertIn("seed 501, start at B: 90.0% passed, Score(", first)
        self.assertIn("start at B: 76.0% passed, Score(", second)

    def test_training_points_and_verdict_follow(self) -> None:
        *_, training, points, verdict = self.lines
        self.assertIn("0 seconds, Tally(steps=0", training)
        self.assertIn("Points(share=0, collisions=2)", points)
        self.assertIn("The couriers passed", verdict)

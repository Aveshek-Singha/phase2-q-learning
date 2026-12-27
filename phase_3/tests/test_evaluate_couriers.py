"""Check the whole test on a small scale."""
from logging import INFO
from unittest import TestCase
from unittest.mock import patch

from evaluate_couriers import evaluate_couriers, log_exam, report_verdict
from exam import EvaluationError, Exam
from tests.exams import create_exam
from tests.practice import create_short
from tests.routes import LOOP, STUCK, Turns, create_policy, list_known_cases


def evaluate(turns: Turns) -> Exam:
    """Train for a moment, but test a policy written by hand."""
    policy = create_policy(turns)
    with patch("evaluate_couriers.freeze", return_value=policy):
        return evaluate_couriers(create_short().settings, list_known_cases())


class Evaluation(TestCase):
    def test_result_joins_the_scores_and_the_training(self) -> None:
        exam = evaluate(LOOP)
        self.assertEqual(len(exam.outcomes), 6)
        self.assertEqual({item.score.passed for item in exam.outcomes}, {8})
        self.assertEqual(exam.tally.steps, 40)
        self.assertGreater(exam.seconds, 0)

    def test_scores_reach_the_log(self) -> None:
        with self.assertLogs("evaluate_couriers", level=INFO) as logs:
            evaluate(LOOP)
        self.assertEqual(len(logs.output), 9)

    def test_weak_policy_stops_with_an_error(self) -> None:
        with self.assertRaisesRegex(EvaluationError, "missed the target"):
            evaluate(STUCK)

    def test_untrained_couriers_fail(self) -> None:
        """Forty steps are too few, so a pass would be a mistake."""
        with self.assertRaises(EvaluationError):
            evaluate_couriers(create_short().settings, list_known_cases())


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

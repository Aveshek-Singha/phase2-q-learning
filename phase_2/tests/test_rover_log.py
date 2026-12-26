"""Check the recorded log against the current code and settings."""
from logging import INFO
from operator import mul
from unittest import TestCase

from coach import create_coach, set_exploration
from configuration import LAKE, TESTS
from exam import Exam
from fleet import Kind
from rover_eval import list_cases, list_diagnostics, log_exam
from tests.notebooks import ROVERS, get_result, run_notebook
from tests.rover_log import WINDOWS, list_messages, read_score
from train_rovers import create_record, run_block
from training import Method
from verdict import calculate_shortest, is_clean

MESSAGES = list_messages()
TRAINING = MESSAGES[:len(WINDOWS)]
*TEST_RUN, VERDICT = MESSAGES[len(WINDOWS):]
# The lines of the exact check come before the runs.
RUNS = TEST_RUN[len(Kind):]
SCORES = tuple(map(read_score, RUNS))


class Training(TestCase):
    def test_first_block_matches_a_new_run(self) -> None:
        """A different seed, rate or reward would change its counts."""
        coach = create_coach(LAKE, Method.EXPECTED)
        with self.assertLogs("train_rovers", level=INFO) as logs:
            run_block(coach, create_record(coach), 0)
        self.assertEqual(logs.records[0].getMessage(), TRAINING[0])

    def test_every_block_is_logged_in_order(self) -> None:
        coach = create_coach(LAKE, Method.EXPECTED)
        for window, message in zip(WINDOWS, TRAINING, strict=True):
            chance = set_exploration(coach, window).chance
            start = f"window {window}, exploration {chance:.2f}, Counts("
            self.assertTrue(message.startswith(start), message)


class FinalTest(TestCase):
    def test_deciding_results_match_the_notebook(self) -> None:
        """Both trainings end with the same moves on every route."""
        exam = get_result(run_notebook(ROVERS), "exam", Exam)
        with self.assertLogs("rover_eval", level=INFO) as logs:
            log_exam(exam)
        expected = [record.getMessage() for record in logs.records]
        self.assertEqual(TEST_RUN[:len(expected)], expected)

    def test_every_planned_run_is_logged_in_order(self) -> None:
        cases = list_cases(TESTS, LAKE.flip) + list_diagnostics(TESTS)
        for case, message in zip(cases, RUNS, strict=True):
            self.assertTrue(message.startswith(f"{case}, Score("), message)

    def test_every_run_is_clean(self) -> None:
        for score in SCORES:
            self.assertTrue(is_clean(score), score)

    def test_every_trip_takes_the_shortest_route(self) -> None:
        shortest = [calculate_shortest(LAKE, kind) for kind in Kind]
        for score in SCORES:
            trips = score.crossings_a, score.crossings_b
            self.assertEqual((score.detours, score.extra), (0, 0))
            self.assertEqual(score.distance, sum(map(mul, trips, shortest)))

    def test_log_ends_with_a_pass(self) -> None:
        self.assertEqual(VERDICT, "The rover policy passed")

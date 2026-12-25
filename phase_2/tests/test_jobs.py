"""Check how one training run of the comparison is judged."""
from logging import INFO
from unittest import TestCase

from exam import Exam
from jobs import create_result, create_short_tests, run_job
from rover_eval import examine
from settings import Evaluation
from study import Candidate, Job
from tests.constants import FLEET
from tests.policies import AROUND, CAREFUL, CARELESS, IDLE
from train_rovers import learn_rovers
from training import Method
from values import Policy

TESTS = Evaluation(
    seeds=(503, 509), ticks=900, progress_seed=307, progress_ticks=300,
    diagnostics=(0, 1), min_trips=2,
)
SHORT = Evaluation(
    seeds=(307,), ticks=300, progress_seed=307, progress_ticks=300,
    diagnostics=(), min_trips=2,
)
# The job must replace the discount, the seed and the length.
LESSON = FLEET._replace(
    window=50, windows=7, interval=150, decay=0.7, floor=0.02, alpha=0.1,
    gamma=0.5, seed=1,
)
JOB = Job(Candidate(Method.EXPECTED, 0.9), seed=17, windows=300)


def run_exams(*policies: Policy) -> tuple[Exam, ...]:
    return tuple(examine(FLEET, SHORT, policy) for policy in policies)


class Tests(TestCase):
    def test_choosing_uses_its_own_seed_and_length(self) -> None:
        self.assertEqual(create_short_tests(TESTS), SHORT)


class Judging(TestCase):
    def test_passing_run_reports_its_fewest_trips(self) -> None:
        exams = run_exams(IDLE, CAREFUL, AROUND, CAREFUL)
        result = create_result(JOB, exams, min_trips=2)
        scores = tuple(row.score for row in exams[-1].outcomes)
        trips = [(row.crossings_a, row.crossings_b) for row in scores]
        self.assertEqual(result, (JOB, True, min(map(min, trips)), 2))

    def test_only_the_last_policy_decides(self) -> None:
        for policy in (IDLE, AROUND, CARELESS):
            exams = run_exams(CAREFUL, CAREFUL, policy)
            result = create_result(JOB, exams, min_trips=2)
            self.assertEqual(result, (JOB, False, 0, 2))

    def test_too_few_trips_fail(self) -> None:
        result = create_result(JOB, run_exams(CAREFUL), min_trips=1000)
        self.assertEqual(result, (JOB, False, 0, 0))


class Running(TestCase):
    def assert_same_run(self, method: Method) -> None:
        job = JOB._replace(candidate=Candidate(method, 0.9))
        settings = LESSON._replace(gamma=0.9, seed=17, windows=300)
        record = learn_rovers(settings, method)
        exams = run_exams(*(row.policy for row in record.samples))
        expected = create_result(job, exams, min_trips=2)
        self.assertEqual(run_job(LESSON, TESTS, job), expected)

    def test_job_trains_with_its_own_settings(self) -> None:
        for method in Method:
            with self.assertLogs("train_rovers", level=INFO):
                self.assert_same_run(method)

    def test_short_training_can_pass(self) -> None:
        with self.assertLogs("train_rovers", level=INFO):
            result = run_job(LESSON, TESTS, JOB)
        self.assertTrue(result.is_passed)
        self.assertGreaterEqual(result.trips, 2)

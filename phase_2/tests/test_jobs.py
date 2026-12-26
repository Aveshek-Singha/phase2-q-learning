"""Check how one training run of the comparison is judged."""
from functools import lru_cache
from logging import INFO
from unittest import TestCase
from unittest.mock import patch

from exam import Exam, Outcome
from jobs import (
    confirm_job, count_faults, create_result, create_short_tests, run_job,
)
from rover_eval import examine
from study import Candidate, Job
from tests.constants import FLEET
from tests.policies import AROUND, CAREFUL, CARELESS, IDLE
from tests.studies import LESSON, PROOFS, SHORT, TESTS
from train_rovers import learn_rovers
from training import Method
from values import Policy

FINAL = TESTS._replace(diagnostics=())
JOB = Job(Candidate(Method.EXPECTED, 0.9), seed=17, windows=300)


def run_exams(*policies: Policy) -> tuple[Exam, ...]:
    return tuple(examine(FLEET, SHORT, policy) for policy in policies)


@lru_cache(maxsize=2)
def train(method: Method) -> tuple[Policy, ...]:
    """Learn with the settings that the job should produce."""
    settings = LESSON._replace(gamma=0.9, seed=17, windows=300)
    record = learn_rovers(settings, method)
    return tuple(sample.policy for sample in record.samples)


def create_exam() -> Exam:
    """Every fault count of this exam differs."""
    exam, *_ = run_exams(CAREFUL)
    case, score = exam.outcomes[0]
    first = Outcome(case, score._replace(collisions=3, detours=5, extra=13))
    second = Outcome(case, score._replace(collisions=7, detours=11, extra=17))
    return Exam(PROOFS, (first, second), exam.outcomes + (first,))


class Tests(TestCase):
    def test_choosing_uses_its_own_seed_and_length(self) -> None:
        self.assertEqual(create_short_tests(TESTS), SHORT)


class Judging(TestCase):
    def test_passing_run_reports_its_fewest_trips(self) -> None:
        exams = run_exams(IDLE, CAREFUL, AROUND, CAREFUL)
        result = create_result(JOB, exams, min_trips=2)
        scores = tuple(row.score for row in exams[-1].outcomes)
        trips = [(row.crossings_a, row.crossings_b) for row in scores]
        fewest = min(map(min, trips))
        self.assertEqual(result, (JOB, True, fewest, 2, (0, 0, 0, 0, 0)))

    def test_only_the_last_policy_decides(self) -> None:
        for policy in (IDLE, AROUND, CARELESS):
            exams = run_exams(CAREFUL, CAREFUL, policy)
            result = create_result(JOB, exams, min_trips=2)
            faults = count_faults(exams[-1])
            self.assertEqual(result, (JOB, False, 0, 2, faults))

    def test_too_few_trips_fail(self) -> None:
        result = create_result(JOB, run_exams(CAREFUL), min_trips=1000)
        self.assertEqual(result, (JOB, False, 0, 0, (0, 0, 0, 0, 0)))

    def test_faults_add_up_both_types_and_all_runs(self) -> None:
        self.assertEqual(count_faults(create_exam()), (5, 3, 10, 16, 30))


class Running(TestCase):
    def test_job_tests_every_saved_policy(self) -> None:
        for method in Method:
            job = JOB._replace(candidate=Candidate(method, 0.9))
            exams = run_exams(*train(method))
            expected = create_result(job, exams, min_trips=2)
            with self.assertLogs("train_rovers", level=INFO):
                self.assertEqual(run_job(LESSON, TESTS, job), expected)

    def test_policies_are_tested_in_the_order_of_training(self) -> None:
        with self.assertLogs("train_rovers", level=INFO):
            with patch("jobs.examine", wraps=examine) as spy:
                run_job(LESSON, TESTS, JOB)
        tested = tuple(call.args[-1] for call in spy.call_args_list)
        self.assertEqual(tested, train(Method.EXPECTED))

    def test_confirming_gives_the_last_policy_the_final_test(self) -> None:
        exam = examine(FLEET, FINAL, train(Method.EXPECTED)[-1])
        expected = create_result(JOB, (exam,), min_trips=2)
        with self.assertLogs("train_rovers", level=INFO):
            self.assertEqual(confirm_job(LESSON, TESTS, JOB), expected)
        self.assertTrue(expected.is_passed)
        self.assertGreaterEqual(expected.trips, 2)

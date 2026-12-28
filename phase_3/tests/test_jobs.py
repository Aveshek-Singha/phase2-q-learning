"""Check the jobs of the comparison and the choice of a discount."""
from unittest import TestCase
from unittest.mock import patch

from evaluate_couriers import evaluate_couriers
from exam import Score
from jobs import configure, create_row, list_jobs, run_job, select_gamma
from study import GAMMAS, TRAINING_SEEDS, ComparisonError, Job, JobRow
from tests.exams import create_exam
from tests.practice import SHORT, create_short
from tests.routes import list_known_cases
from tests.team_cases import STARTS_PER_LAYOUT
from training import Tally

SETTINGS = create_short().settings


def create_result(gamma: float, passed: int, collisions: int) -> JobRow:
    job = Job(gamma, seed=101)
    exam = create_exam(passed)
    return create_row(job, exam._replace(history=(Tally(0, collisions),)))


class Jobs(TestCase):
    def test_both_discounts_use_the_same_seeds(self) -> None:
        first = [(0.9, 101), (0.9, 102), (0.9, 103)]
        second = [(0.8, 101), (0.8, 102), (0.8, 103)]
        self.assertEqual([*list_jobs()], first + second)

    def test_only_discount_and_seed_change(self) -> None:
        changed = configure(SETTINGS, Job(gamma=0.7, seed=5))
        learning = SETTINGS.learning._replace(gamma=0.7, seed=5)
        self.assertEqual(changed, SETTINGS._replace(learning=learning))

    def test_job_passes_settings_to_training(self) -> None:
        cases = list_known_cases()
        job = Job(GAMMAS[-1], TRAINING_SEEDS[0])
        spy = patch("jobs.evaluate_couriers", wraps=evaluate_couriers)
        with spy as run:
            run_job(SETTINGS, cases, job)
        run.assert_called_once_with(configure(SETTINGS, job), cases)

    def test_job_trains_with_its_own_settings(self) -> None:
        cases = list_known_cases()
        for seed in TRAINING_SEEDS[:2]:
            row = run_job(SETTINGS, cases, Job(GAMMAS[-1], seed))
            self.assertEqual(row.seed, seed)
            self.assertEqual(row.steps, SHORT.steps)
            self.assertEqual(row.cases, STARTS_PER_LAYOUT // 2)


class Rows(TestCase):
    def test_row_shows_the_last_totals_and_the_weakest_order(self) -> None:
        history = Tally(), Tally(steps=9, collisions=8, deliveries=7)
        exam = create_exam(80, 70, 90)
        changed = exam._replace(history=history, seconds=1.26)
        row = create_row(Job(0.8, 101), changed)
        self.assertEqual(row, (0.8, 101, 9, 8, 7, 1.3, 100, 70, 0, 30))

    def test_row_shows_collisions_of_the_test(self) -> None:
        outcome, = create_exam(60).outcomes
        score = Score(100, 60, 60, 0, collided=30, late=10)
        scored = outcome._replace(score=score)
        exam = create_exam(60)._replace(outcomes=(scored,))
        self.assertEqual(create_row(Job(0.8, 101), exam)[-2:], (30, 10))


class Choice(TestCase):
    def test_weakest_seed_decides(self) -> None:
        """The other discount has the better average."""
        steady = create_result(0.9, 80, 5), create_result(0.9, 81, 5)
        mixed = create_result(0.8, 79, 0), create_result(0.8, 99, 0)
        self.assertEqual(select_gamma(steady + mixed), 0.9)

    def test_advised_discount_wins_a_complete_tie(self) -> None:
        rows = create_result(0.9, 80, 5), create_result(0.8, 80, 5)
        self.assertEqual(select_gamma(rows), 0.9)

    def test_missed_target_stops_the_choice(self) -> None:
        """One weak seed is enough for both discounts."""
        first = create_result(0.9, 74, 5), create_result(0.9, 99, 5)
        second = create_result(0.8, 73, 5), create_result(0.8, 99, 5)
        with self.assertRaisesRegex(ComparisonError, "every seed"):
            select_gamma(first + second)

    def test_fewer_collisions_settle_a_tie(self) -> None:
        costly = create_result(0.9, 80, 5), create_result(0.9, 80, 6)
        cheap = create_result(0.8, 80, 7), create_result(0.8, 80, 3)
        self.assertEqual(select_gamma(costly + cheap), 0.8)

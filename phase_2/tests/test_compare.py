"""Check the rules that choose the learning settings."""
from unittest import TestCase

from compare import list_candidates, list_jobs, select_candidate
from settings import Experiment
from study import Candidate, ComparisonError, Job, JobResult, JobResults
from training import Method

STUDY = Experiment(
    gammas=(0.9, 0.95), seeds=(3, 5), confirm_seeds=(7,), screen_windows=40,
)
SAMPLED_LOW = Candidate(Method.SAMPLED, 0.9)
SAMPLED_HIGH = Candidate(Method.SAMPLED, 0.95)
EXPECTED_LOW = Candidate(Method.EXPECTED, 0.9)
EXPECTED_HIGH = Candidate(Method.EXPECTED, 0.95)
CANDIDATES = (SAMPLED_LOW, SAMPLED_HIGH, EXPECTED_LOW, EXPECTED_HIGH)

type Marks = tuple[bool, int, int]
PASS, FAIL = (True, 100, 3), (False, 0, 0)


def create_results(marks: dict[Job, Marks], other: Marks) -> JobResults:
    """Give the other marks to every job without its own."""
    jobs = list_jobs(STUDY)
    return tuple(JobResult(job, *marks.get(job, other)) for job in jobs)


def mark(candidate: Candidate, first: Marks, second: Marks) -> JobResults:
    """Only this candidate differs from a plain pass."""
    jobs = (Job(candidate, seed, 40) for seed in (3, 5))
    return create_results(dict(zip(jobs, (first, second))), PASS)


class Plan(TestCase):
    def test_every_method_meets_every_discount(self) -> None:
        self.assertEqual(list_candidates(STUDY), CANDIDATES)

    def test_every_candidate_trains_with_the_same_seeds(self) -> None:
        expected = tuple(
            Job(candidate, seed, windows=40)
            for candidate in CANDIDATES for seed in (3, 5)
        )
        self.assertEqual(list_jobs(STUDY), expected)


class Choice(TestCase):
    def assert_chosen(self, results: JobResults, best: Candidate) -> None:
        """The order of the results must not matter."""
        self.assertEqual(select_candidate(STUDY, results), best)
        self.assertEqual(select_candidate(STUDY, results[::-1]), best)

    def test_more_passing_seeds_beat_more_trips(self) -> None:
        jobs = (Job(EXPECTED_HIGH, seed, 40) for seed in (3, 5))
        slow = dict.fromkeys(jobs, (True, 1, 1))
        rich = {Job(SAMPLED_LOW, 3, 40): (True, 900, 9)}
        self.assert_chosen(create_results(slow | rich, FAIL), EXPECTED_HIGH)

    def test_more_trips_beat_more_passing_checks(self) -> None:
        results = mark(EXPECTED_LOW, (True, 101, 1), (True, 100, 1))
        self.assert_chosen(results, EXPECTED_LOW)

    def test_trips_of_all_seeds_count(self) -> None:
        results = mark(EXPECTED_LOW, (True, 150, 3), (True, 40, 3))
        self.assert_chosen(results, SAMPLED_LOW)

    def test_more_passing_checks_break_a_tie(self) -> None:
        results = mark(SAMPLED_HIGH, PASS, (True, 100, 4))
        self.assert_chosen(results, SAMPLED_HIGH)

    def test_checks_of_all_seeds_count(self) -> None:
        results = mark(SAMPLED_HIGH, (True, 100, 4), (True, 100, 1))
        self.assert_chosen(results, SAMPLED_LOW)

    def test_first_candidate_wins_a_full_tie(self) -> None:
        self.assert_chosen(create_results({}, PASS), SAMPLED_LOW)


class Refusal(TestCase):
    def assert_refused(self, results: JobResults, reason: str) -> None:
        with self.assertRaisesRegex(ComparisonError, reason):
            select_candidate(STUDY, results)

    def test_one_failed_seed_is_not_good_enough(self) -> None:
        marks = {Job(row, 5, 40): PASS for row in CANDIDATES}
        self.assert_refused(create_results(marks, FAIL), "every seed")

    def test_missing_repeated_and_foreign_runs(self) -> None:
        results = create_results({}, PASS)
        foreign = results[0]._replace(job=Job(SAMPLED_LOW, 4, 40))
        self.assert_refused(results[1:], "planned runs")
        self.assert_refused(results + results[:1], "planned runs")
        self.assert_refused((foreign, *results[1:]), "planned runs")

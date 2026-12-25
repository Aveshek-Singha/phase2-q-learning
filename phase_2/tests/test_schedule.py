"""Check which training runs the comparison plans."""
from unittest import TestCase

from configuration import CONFIG, parse
from schedule import list_candidates, list_final_jobs, list_jobs
from study import Job
from tests.studies import CANDIDATES, LESSON, SAMPLED_HIGH, STUDY


class Plan(TestCase):
    def test_every_method_meets_every_discount(self) -> None:
        self.assertEqual(list_candidates(STUDY), CANDIDATES)

    def test_every_candidate_trains_with_the_same_seeds(self) -> None:
        expected = tuple(
            Job(candidate, seed, windows=40)
            for candidate in CANDIDATES for seed in (3, 5)
        )
        self.assertEqual(list_jobs(STUDY), expected)

    def test_winner_trains_with_new_seeds_and_two_lengths(self) -> None:
        study = STUDY._replace(confirm_seeds=(7, 11))
        lake = LESSON._replace(windows=60)
        settings = parse(CONFIG)._replace(rovers=lake, experiment=study)
        runs = ((7, 40), (11, 40), (7, 60), (11, 60))
        expected = tuple(Job(SAMPLED_HIGH, *run) for run in runs)
        self.assertEqual(list_final_jobs(settings, SAMPLED_HIGH), expected)

"""Check the recorded comparison that is kept in the repository."""
from unittest import TestCase

from artifacts import RESULTS, StudyFile
from compare import select_candidate
from configuration import CONFIG, LAKE, parse
from schedule import list_final_jobs
from study import Candidate
from tests.studies import load_both
from training import Method


class Recorded(TestCase):
    def test_recorded_runs_used_the_current_settings(self) -> None:
        settings, used = parse(CONFIG), parse(RESULTS / StudyFile.SETTINGS)
        self.assertEqual(used.rovers, settings.rovers)
        self.assertEqual(used.evaluation, settings.evaluation)
        self.assertEqual(used.experiment, settings.experiment)

    def test_recorded_lines_end_alike_on_every_system(self) -> None:
        for name in StudyFile:
            self.assertNotIn(b"\r", (RESULTS / name).read_bytes())

    def test_every_confirmation_run_passed(self) -> None:
        _, final = load_both(RESULTS)
        self.assertTrue(all(result.is_passed for result in final))

    def test_recorded_runs_fit_the_settings_and_their_choice(self) -> None:
        settings = parse(CONFIG)
        first, final = load_both(RESULTS)
        best = select_candidate(settings.experiment, first)
        self.assertEqual(best, Candidate(Method.EXPECTED, LAKE.gamma))
        jobs = tuple(result.job for result in final)
        self.assertEqual(jobs, list_final_jobs(settings, best))

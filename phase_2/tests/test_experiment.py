"""Check a small comparison from training to the saved tables."""
from functools import partial
from logging import INFO
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from artifacts import StudyFile
from configuration import CONFIG, parse
from experiment import create_folder, run_experiment, run_jobs
from job_table import describe_result
from jobs import confirm_job, run_job
from settings import Experiment
from study import Candidate, ComparisonError, Job
from tests.studies import LESSON, TESTS, load_both
from training import Method

STUDY = Experiment(
    gammas=(0.9,), seeds=(17,), confirm_seeds=(29,), screen_windows=300,
)
HOPELESS = STUDY._replace(screen_windows=1)
SETTINGS = parse(CONFIG)._replace(
    rovers=LESSON._replace(windows=450), evaluation=TESTS, experiment=STUDY,
)
WINNER = Candidate(Method.EXPECTED, 0.9)
FIRST = tuple(Job(Candidate(method, 0.9), 17, 300) for method in Method)
PREFIX = "INFO:experiment:"
PARTIAL = {StudyFile.COMPARISON, StudyFile.SETTINGS}
CHOOSE = partial(run_job, LESSON, TESTS)
CONFIRM = partial(confirm_job, LESSON, TESTS)
FINAL = (Job(WINNER, 29, 300), Job(WINNER, 29, 450))


class Success(TestCase):
    def test_tables_match_jobs_that_run_one_by_one(self) -> None:
        with TemporaryDirectory() as parent:
            results = run_experiment(SETTINGS, Path(parent) / "run")
            first, final = load_both(Path(parent) / "run")
        self.assertEqual(final, results)
        self.assertEqual(first, tuple(map(CHOOSE, FIRST)))
        self.assertEqual(final, tuple(map(CONFIRM, FINAL)))


class Start(TestCase):
    def test_settings_are_saved_and_the_folder_is_named(self) -> None:
        with TemporaryDirectory() as parent:
            folder = Path(parent) / "run"
            with self.assertLogs("experiment", level=INFO) as logs:
                create_folder(SETTINGS, folder)
            self.assertEqual(parse(folder / StudyFile.SETTINGS), SETTINGS)
        self.assertEqual(logs.output, [f"{PREFIX}Results go to {folder}"])


class Logs(TestCase):
    def test_log_shows_each_result(self) -> None:
        jobs = (FIRST[0]._replace(windows=1), FIRST[1]._replace(windows=1))
        with self.assertLogs("experiment", level=INFO) as logs:
            results = run_jobs(CHOOSE, jobs)
        lines = [PREFIX + text for text in map(describe_result, results)]
        self.assertEqual(logs.output, lines)
        self.assertEqual(tuple(result.job for result in results), jobs)


class Refusal(TestCase):
    def test_failed_comparison_still_leaves_its_table(self) -> None:
        settings = SETTINGS._replace(experiment=HOPELESS)
        with TemporaryDirectory() as parent:
            with self.assertRaisesRegex(ComparisonError, "every seed"):
                run_experiment(settings, Path(parent) / "run")
            names = {path.name for path in Path(parent).glob("run/*")}
        self.assertEqual(names, PARTIAL)

    def test_existing_folder_is_never_reused(self) -> None:
        with TemporaryDirectory() as folder:
            with self.assertRaises(FileExistsError):
                run_experiment(SETTINGS, Path(folder))
            self.assertEqual(list(Path(folder).iterdir()), [])

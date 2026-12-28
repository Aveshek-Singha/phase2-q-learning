"""Check a small comparison from training to the saved table."""
from logging import INFO
from unittest.mock import patch

from artifacts import Artifact
from compare_discounts import compare_discounts
from configuration import load_settings
from jobs import create_row, list_jobs, run_job
from study import ComparisonError, JobRow
from tests.exams import create_exam
from tests.folders import FolderCase, read_table
from tests.practice import create_short
from tests.routes import list_known_cases

SETTINGS, CASES = create_short().settings, list_known_cases()
GOOD_ROWS = tuple(create_row(job, create_exam(90)) for job in list_jobs())


def describe(row: JobRow) -> dict[str, str]:
    return {name: str(value) for name, value in row._asdict().items()}


def drop_time(row: dict[str, str]) -> dict[str, str]:
    """The time differs between two equal trainings."""
    return row | {"seconds": ""}


def list_expected() -> list[dict[str, str]]:
    """Run the same jobs one by one in this process."""
    rows = (run_job(SETTINGS, CASES, job) for job in list_jobs())
    return [drop_time(describe(row)) for row in rows]


class Comparison(FolderCase):
    def compare(self) -> None:
        """The trainings are too short, but their rows are saved."""
        compare_discounts(SETTINGS, CASES, self.folder)

    def test_processes_give_the_same_rows_as_one_by_one(self) -> None:
        with self.assertLogs("compare_discounts", level=INFO) as logs:
            self.assertRaises(ComparisonError, self.compare)
        self.assertEqual(len(logs.output), 6)
        saved = read_table(self.folder / Artifact.COMPARISON)
        self.assertEqual([*map(drop_time, saved)], list_expected())

    def test_choice_and_settings_are_recorded(self) -> None:
        with self.assertLogs("compare_discounts", level=INFO) as logs:
            with patch("compare_discounts.run_jobs", return_value=GOOD_ROWS):
                self.compare()
        self.assertIn("Chosen discount: 0.9", logs.output[-1])
        saved = load_settings(self.folder / Artifact.SETTINGS)
        self.assertEqual(saved, SETTINGS)

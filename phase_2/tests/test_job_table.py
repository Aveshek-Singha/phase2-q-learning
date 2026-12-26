"""Check that saved results come back unchanged or not at all."""
from logging import ERROR
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from job_table import describe_result, load_results, save_results
from study import Candidate, ComparisonError, Faults, Job, JobResult
from training import Method

# Every number differs, so a swapped column cannot stay hidden.
GOOD = JobResult(
    Job(Candidate(Method.EXPECTED, 0.92), seed=17, windows=2500),
    is_passed=True, trips=592, passed_checks=3, faults=Faults(0, 0, 0, 0, 0),
)
BAD = JobResult(
    Job(Candidate(Method.SAMPLED, 0.99), seed=41, windows=30),
    is_passed=False, trips=0, passed_checks=1, faults=Faults(2, 4, 5, 6, 8),
)
HEADER = (
    "method,gamma,seed,windows,is_passed,trips,passed_checks,"
    "wrong_views,stuck_views,collisions,detours,extra_cells"
)
LINES = (
    "expected,0.92,17,2500,True,592,3,0,0,0,0,0",
    "sampled,0.99,41,30,False,0,1,2,4,5,6,8",
)
BROKEN = (
    "", "method,gamma", LINES[0], f"{HEADER}\nexpected,0.92",
    f"{HEADER}\n{LINES[0]},7", f"{HEADER}\n{LINES[0][:-2]}",
    f"{HEADER}\n{LINES[0].replace('True', 'yes')}",
    f"{HEADER}\n{LINES[0].replace('expected', 'guessed')}",
    f"{HEADER}\n{LINES[0].replace('592', 'many')}",
)


class Table(TestCase):
    def test_table_shows_every_value_in_its_column(self) -> None:
        with TemporaryDirectory() as folder:
            path = Path(folder) / "table.csv"
            save_results(path, (GOOD, BAD))
            lines = path.read_text(encoding="utf8").splitlines()
        self.assertEqual(lines, [HEADER, *LINES])

    def test_loading_returns_the_saved_results(self) -> None:
        with TemporaryDirectory() as folder:
            path = Path(folder) / "table.csv"
            save_results(path, (GOOD, BAD))
            self.assertEqual(load_results(path), (GOOD, BAD))


class Text(TestCase):
    def test_text_names_every_value(self) -> None:
        text = (
            "method sampled, gamma 0.99, seed 41, windows 30, "
            "is_passed False, trips 0, passed_checks 1, wrong_views 2, "
            "stuck_views 4, collisions 5, detours 6, extra_cells 8"
        )
        self.assertEqual(describe_result(BAD), text)


class Refusal(TestCase):
    def assert_refused(self, path: Path) -> None:
        with self.assertLogs("job_table", level=ERROR):
            with self.assertRaisesRegex(ComparisonError, "Invalid table"):
                load_results(path)

    def test_broken_tables_are_logged_and_refused(self) -> None:
        with TemporaryDirectory() as folder:
            path = Path(folder) / "table.csv"
            for text in BROKEN:
                path.write_text(text, encoding="utf8")
                self.assert_refused(path)

    def test_missing_table_is_logged_and_refused(self) -> None:
        with TemporaryDirectory() as folder:
            self.assert_refused(Path(folder) / "table.csv")

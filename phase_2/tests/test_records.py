"""Check that the recorded runs belong to the current code."""
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from artifacts import Artifact, RoverFile, StudyFile
from configuration import BOARD, LAKE, STUDY, TESTS, parse
from evidence import create_report, save_summary, save_tables
from rover_eval import list_cases, list_diagnostics
from rover_evidence import configure_example
from rover_style import CHART_INTERVAL
from settings import Settings
from tests.notebooks import ROVERS, list_code_cells, read_output
from tests.records import (
    COURIER_RUN, COURIER_TEXTS, KEPT, ROVER_RUN, TEST_LOG, list_texts,
)
from tests.runs import train_once
from tests.short_run import read_table

LAST_WINDOW = f"window {LAKE.windows}, exploration {LAKE.floor},"
CLEAN_SCORE = "Score(wrong_a=0, wrong_b=0, collisions=0, soaked=0,"


def save_courier(folder: Path) -> None:
    run = train_once(BOARD)
    save_tables(folder, run)
    save_summary(folder / Artifact.SUMMARY, create_report(run))


class Folders(TestCase):
    def test_folders_hold_only_the_chosen_files(self) -> None:
        for folder, expected in KEPT.items():
            names = {path.name for path in folder.iterdir()}
            self.assertEqual(names, expected)

    def test_recorded_lines_end_alike_on_every_system(self) -> None:
        for path in list_texts():
            self.assertNotIn(b"\r", path.read_bytes())


class CourierRun(TestCase):
    def test_recorded_tables_match_a_new_run(self) -> None:
        with TemporaryDirectory() as folder:
            save_courier(Path(folder))
            for name in COURIER_TEXTS:
                repeated = (Path(folder) / name).read_bytes()
                self.assertEqual(repeated, (COURIER_RUN / name).read_bytes())


class RoverRun(TestCase):
    def test_recorded_run_used_the_current_settings(self) -> None:
        used = parse(ROVER_RUN / StudyFile.SETTINGS)
        expected = Settings(BOARD, configure_example(), TESTS, STUDY)
        self.assertEqual(used, expected)

    def test_recorded_curves_add_up_to_the_notebook(self) -> None:
        """Another test runs the notebook again."""
        _, _, *rows = read_table(ROVER_RUN / RoverFile.CURVES)
        means = (float(collisions) for _, _, collisions, *_ in rows)
        total = round(sum(means) * CHART_INTERVAL)
        text = "".join(map(read_output, list_code_cells(ROVERS)))
        self.assertRegex(text, f"collisions: +{total:,}\n")


class FinalTest(TestCase):
    """The log of the full training and its test."""

    def test_log_covers_the_training_and_ends_with_a_pass(self) -> None:
        text = TEST_LOG.read_text(encoding="utf8")
        self.assertIn(LAST_WINDOW, text)
        self.assertTrue(text.endswith("The rover policy passed\n"))

    def test_every_planned_run_is_logged_without_a_fault(self) -> None:
        text = TEST_LOG.read_text(encoding="utf8")
        cases = list_cases(TESTS, LAKE.flip) + list_diagnostics(TESTS)
        for case in cases:
            self.assertIn(f"{case}, {CLEAN_SCORE}", text)

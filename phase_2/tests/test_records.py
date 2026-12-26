"""Check that the recorded runs belong to the current code."""
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from artifacts import Artifact, RoverFile, StudyFile
from chart_data import Curves
from configuration import BOARD, STUDY, TESTS, parse
from evidence import create_report, save_summary, save_tables
from rover_evidence import configure_example, save_curves
from settings import Settings
from tests.notebooks import ROVERS, get_result, run_notebook
from tests.records import (
    COURIER_RUN, COURIER_TEXTS, KEPT, ROVER_RUN, list_texts,
)
from tests.runs import train_once


def save_courier(folder: Path) -> None:
    run = train_once(BOARD)
    save_tables(folder, run)
    save_summary(folder / Artifact.SUMMARY, create_report(run))


def repeat_curves() -> bytes:
    """The rover notebook trains in the same way as the recorded run."""
    curves = get_result(run_notebook(ROVERS), "curves", Curves)
    with TemporaryDirectory() as folder:
        save_curves(Path(folder), curves)
        return (Path(folder) / RoverFile.CURVES).read_bytes()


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

    def test_recorded_curves_match_a_new_run(self) -> None:
        recorded = (ROVER_RUN / RoverFile.CURVES).read_bytes()
        self.assertEqual(repeat_curves(), recorded)

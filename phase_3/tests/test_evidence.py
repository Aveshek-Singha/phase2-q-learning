"""Check the files of a recorded run."""
import json
from logging import INFO

from artifacts import OUTPUTS, Artifact
from configuration import SETTINGS, load_settings
from evidence import (
    create_folder, create_summary, get_run_folder, save_exam,
)
from tests.exams import create_exam
from tests.folders import FolderCase
from training import Tally

HISTORY = Tally(), Tally(steps=64, collisions=400)
SCORE_LINES = [
    "seed,start,cases,passed,quick,shared,collided,late",
    "501,B,100,90,90,0,0,10",
]


class Start(FolderCase):
    def test_settings_are_saved_and_the_folder_is_named(self) -> None:
        with self.assertLogs("evidence", level=INFO) as logs:
            create_folder(SETTINGS, self.folder / "new")
        saved = load_settings(self.folder / "new" / Artifact.SETTINGS)
        self.assertEqual(saved, SETTINGS)
        self.assertIn(str(self.folder / "new"), logs.output[0])

    def test_existing_results_are_never_replaced(self) -> None:
        create_folder(SETTINGS, self.folder)
        with self.assertRaises(FileExistsError):
            create_folder(SETTINGS, self.folder)

    def test_every_run_gets_its_own_folder(self) -> None:
        first, second = get_run_folder(), get_run_folder()
        self.assertNotEqual(first, second)
        self.assertEqual((first.parent, OUTPUTS.name), (OUTPUTS, "phase_3"))


class Results(FolderCase):
    def setUp(self) -> None:
        super().setUp()
        self.folder.mkdir()
        exam = create_exam(90)._replace(history=HISTORY, seconds=12.52)
        save_exam(self.folder, exam)

    def read_lines(self, name: Artifact) -> list[str]:
        return (self.folder / name).read_text("utf8").splitlines()

    def test_tables(self) -> None:
        self.assertEqual(self.read_lines(Artifact.SCORES), SCORE_LINES)
        *_, last = self.read_lines(Artifact.TRAINING)
        self.assertEqual(last, "64,400,0,0,0,0,0.0")

    def test_summary(self) -> None:
        summary = json.loads("".join(self.read_lines(Artifact.SUMMARY)))
        points = {"share_points": 1, "collision_points": 2}
        expected = {"is_passed": True, "seconds": 12.5} | points
        self.assertEqual(summary, expected)

    def test_summary_of_a_failure(self) -> None:
        self.assertFalse(create_summary(create_exam(74)).is_passed)

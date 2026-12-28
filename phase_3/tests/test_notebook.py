"""Check the saved notebook with a new run on a small scale."""
import sys
from unittest import TestCase
from unittest.mock import patch

from tests.notebooks import read_output, run_cells, split_cells
from tests.practice import create_short
from tests.routes import list_known_cases

SETTINGS = create_short().settings
SAME = "same {} as the recorded run: True"


class SavedNotebook(TestCase):
    def setUp(self) -> None:
        """The notebook changes the list of folders for imports."""
        self.enterContext(patch("sys.path", [*sys.path]))
        self.early, self.late = split_cells()

    def test_text_before_the_training_matches_a_new_run(self) -> None:
        saved = [read_output(cell) for cell in self.early]
        self.assertEqual(run_cells(self.early, {}), saved)

    def test_later_cells_run_with_a_short_training(self) -> None:
        """The full training would take too long for a unit test."""
        names: dict[str, object] = {}
        run_cells(self.early, names)
        names |= {"SETTINGS": SETTINGS, "list_cases": list_known_cases}
        first, *_ = run_cells(self.late, names)
        self.assertRegex(first, r"steps: +40\n")

    def test_saved_run_equals_the_recorded_one(self) -> None:
        saved = "".join(read_output(cell) for cell in self.late)
        for name in ("totals", "scores"):
            self.assertIn(SAME.format(name), saved)

"""Check the saved notebook with a new run on a small scale."""
import sys
from base64 import b64encode
from unittest import TestCase
from unittest.mock import patch

from artifacts import FINAL_RUN, PICTURES, Artifact
from tests.notebooks import NOTEBOOK, read_output, run_cells, split_cells
from tests.practice import create_short
from tests.routes import list_known_cases
from tests.team_cases import TEAM_ROWS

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

    def test_team_csv_matches_notebook(self) -> None:
        saved = "".join(read_output(cell) for cell in self.late)
        table = (FINAL_RUN / Artifact.TEAM_SCORES).read_text("utf8")
        self.assertEqual(len(table.splitlines()), TEAM_ROWS + 1)
        self.assertIn(table.strip(), saved)

    def test_pictures_of_the_readme_come_from_the_notebook(self) -> None:
        text = NOTEBOOK.read_text("utf8")
        pictures = tuple(PICTURES.iterdir())
        self.assertEqual(len(pictures), 2)
        for path in pictures:
            code = b64encode(path.read_bytes()).decode()
            self.assertIn(code, text)

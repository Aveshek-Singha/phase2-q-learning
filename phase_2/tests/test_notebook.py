"""Check the saved notebooks against a new run of their code."""
import re
from pathlib import Path
from unittest import TestCase

from exam import Exam
from tests.limits import NotebookRun
from tests.notebooks import (
    COURIER, COURIERS, ROVERS, get_result,
    list_code_cells, read_output, run_notebook,
)
from tests.style import audit

# How many charts each notebook shows.
CHART_COUNTS = {COURIER: 2, ROVERS: 5, COURIERS: 4}
# JSON stores each backslash of a Windows path twice.
LOCAL_PATH = re.compile(r"\b[A-Za-z]:(\\\\|/)\w|/Users/|/home/")
FAILURE = re.compile(r'"output_type": "error"|"name": "stderr"')


class SavedNotebook(TestCase):
    def compare_text(self, path: Path) -> None:
        saved = [read_output(cell) for cell in list_code_cells(path)]
        self.assertEqual(run_notebook(path).texts, saved)

    def test_courier_text_matches_a_new_run(self) -> None:
        self.compare_text(COURIER)

    def test_rover_text_matches_a_new_run(self) -> None:
        self.compare_text(ROVERS)

    def test_result_of_another_type_is_refused(self) -> None:
        with self.assertRaises(TypeError):
            get_result(NotebookRun([], {"exam": None}), "exam", Exam)

    def test_cells_ran_once_in_order(self) -> None:
        for path in CHART_COUNTS:
            cells = list_code_cells(path)
            counts = [cell.get("execution_count") for cell in cells]
            self.assertEqual(counts, list(range(1, len(counts) + 1)))

    def test_every_code_cell_follows_the_rules(self) -> None:
        for path in CHART_COUNTS:
            errors = [row for row in audit(path) if row.code]
            self.assertEqual(errors, [])

    def test_saved_files_have_no_errors_or_local_paths(self) -> None:
        for path in CHART_COUNTS:
            text = path.read_text(encoding="utf8")
            self.assertIsNone(FAILURE.search(text))
            self.assertIsNone(LOCAL_PATH.search(text))

    def test_path_check_finds_local_folders(self) -> None:
        for folder in ("C:\\\\work", "D:/work", "/home/name"):
            self.assertIsNotNone(LOCAL_PATH.search(folder))

    def test_saved_output_includes_charts(self) -> None:
        for path, count in CHART_COUNTS.items():
            text = path.read_text(encoding="utf8")
            self.assertEqual(text.count('"image/png": '), count)

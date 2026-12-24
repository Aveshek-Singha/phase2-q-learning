"""Check the saved notebook against a new run of its code."""
import re
from contextlib import chdir, redirect_stdout
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from json_input import decode_file
from settings import ROOT, Json
from tests.sources import get_cell, get_cells, join_code, parse_cells
from tests.style import audit

NOTEBOOK_PATH = ROOT.parent / "01_transport.ipynb"
# JSON stores each backslash of a Windows path twice.
LOCAL_PATH = re.compile(r"\b[A-Za-z]:(\\\\|/)\w|/Users/|/home/")
FAILURE = re.compile(r'"output_type": "error"|"name": "stderr"')


def list_code_cells() -> list[dict[str, Json]]:
    cells = map(get_cell, get_cells(decode_file(NOTEBOOK_PATH)))
    return [cell for cell in cells if cell.get("cell_type") == "code"]


def read_output(cell: dict[str, Json]) -> str:
    """Join the printed text. A chart has none."""
    outputs = map(get_cell, parse_cells(cell.get("outputs")))
    return "".join(join_code(output.get("text", "")) for output in outputs)


def run_cell(cell: dict[str, Json], names: dict[str, object]) -> str:
    with redirect_stdout(StringIO()) as output:
        exec(join_code(cell.get("source")), names)
    return output.getvalue()


def run_notebook(folder: Path) -> list[str]:
    """Save files in a temporary folder and skip the Jupyter display."""
    names: dict[str, object] = {}
    display = patch("matplotlib.pyplot.switch_backend")
    outputs = patch("evidence.OUTPUTS", folder)
    with chdir(ROOT.parent), display, outputs:
        return [run_cell(cell, names) for cell in list_code_cells()]


class SavedNotebook(TestCase):
    def test_saved_text_matches_a_new_run(self) -> None:
        saved = [read_output(cell) for cell in list_code_cells()]
        with TemporaryDirectory() as folder:
            printed = run_notebook(Path(folder))
        self.assertEqual(saved, printed)

    def test_cells_ran_once_in_order(self) -> None:
        counts = [cell.get("execution_count") for cell in list_code_cells()]
        self.assertEqual(counts, list(range(1, len(counts) + 1)))

    def test_every_code_cell_follows_the_rules(self) -> None:
        errors = tuple(row for row in audit(NOTEBOOK_PATH) if row.code)
        self.assertEqual(errors, ())

    def test_saved_file_has_no_errors_or_local_paths(self) -> None:
        text = NOTEBOOK_PATH.read_text(encoding="utf8")
        self.assertIsNone(FAILURE.search(text))
        self.assertIsNone(LOCAL_PATH.search(text))

    def test_path_check_finds_local_folders(self) -> None:
        for folder in ("C:\\\\work", "D:/work", "/home/name"):
            self.assertIsNotNone(LOCAL_PATH.search(folder))

    def test_saved_output_includes_charts(self) -> None:
        text = NOTEBOOK_PATH.read_text(encoding="utf8")
        self.assertEqual(text.count('"image/png": '), 2)

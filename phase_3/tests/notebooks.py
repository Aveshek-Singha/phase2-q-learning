"""Read the saved notebook and run its code again."""
import json
from contextlib import chdir, redirect_stdout
from io import StringIO
from unittest.mock import patch

from rules import ROOT
from tests.cells import Book, CodeCell, CodeCells

NOTEBOOK = ROOT.parent / "03_dqn.ipynb"
# The first cell that takes long contains this text.
TRAINING = "train(SETTINGS)"


def list_code_cells() -> CodeCells:
    book: Book = json.loads(NOTEBOOK.read_text("utf8"))
    cells = book["cells"]
    return tuple(cell for cell in cells if cell["cell_type"] == "code")


def split_cells() -> tuple[CodeCells, CodeCells]:
    """Return the cells before the training and the others."""
    cells = list_code_cells()
    starts = [TRAINING in "".join(cell["source"]) for cell in cells]
    place = starts.index(True)
    return cells[:place], cells[place:]


def read_output(cell: CodeCell) -> str:
    texts = (output.get("text", []) for output in cell["outputs"])
    return "".join("".join(text) for text in texts)


def run_cell(cell: CodeCell, names: dict[str, object]) -> str:
    with redirect_stdout(StringIO()) as output:
        exec("".join(cell["source"]), names)
    return output.getvalue()


def run_cells(cells: CodeCells, names: dict[str, object]) -> list[str]:
    """Skip the Jupyter display."""
    with chdir(ROOT.parent), patch("matplotlib.pyplot.switch_backend"):
        return [run_cell(cell, names) for cell in cells]

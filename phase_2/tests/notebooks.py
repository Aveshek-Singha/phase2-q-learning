"""Read the saved notebooks and run their code again."""
from contextlib import chdir, redirect_stdout
from functools import lru_cache
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from chart_data import Curves
from exam import Exam
from json_input import decode_file
from settings import ROOT, Json
from tests.limits import NotebookRun
from tests.sources import get_cell, get_cells, join_code, parse_cells

COURIER = ROOT.parent / "01_transport.ipynb"
ROVERS = ROOT.parent / "02_rovers.ipynb"
# Phase 3 runs this one in its own tests.
COURIERS = ROOT.parent / "03_dqn.ipynb"
# Where the courier notebook saves its files.
OUTPUTS = "evidence.OUTPUTS"


def list_code_cells(path: Path) -> list[dict[str, Json]]:
    cells = map(get_cell, get_cells(decode_file(path)))
    return [cell for cell in cells if cell.get("cell_type") == "code"]


def read_output(cell: dict[str, Json]) -> str:
    """Join the printed text. A chart has none."""
    outputs = map(get_cell, parse_cells(cell.get("outputs")))
    return "".join(join_code(output.get("text", "")) for output in outputs)


def run_cell(cell: dict[str, Json], names: dict[str, object]) -> str:
    with redirect_stdout(StringIO()) as output:
        exec(join_code(cell.get("source")), names)
    return output.getvalue()


def run_cells(path: Path, names: dict[str, object]) -> list[str]:
    """Skip the Jupyter display."""
    cells = list_code_cells(path)
    with chdir(ROOT.parent), patch("matplotlib.pyplot.switch_backend"):
        return [run_cell(cell, names) for cell in cells]


@lru_cache(maxsize=2)
def run_notebook(path: Path) -> NotebookRun:
    """Run each notebook once and share the result between tests."""
    names: dict[str, object] = {}
    with TemporaryDirectory() as folder, patch(OUTPUTS, Path(folder)):
        return NotebookRun(run_cells(path, names), names)


def get_result[Item: (Curves, Exam)](
    run: NotebookRun, name: str, kind: type[Item]
) -> Item:
    value = run.names[name]
    if isinstance(value, kind):
        return value
    raise TypeError(f"Unexpected type of {name}")

"""Read the saved notebooks and run their code again."""
from contextlib import chdir, redirect_stdout
from io import StringIO
from pathlib import Path
from unittest.mock import patch

from json_input import decode_file
from settings import ROOT, Json
from tests.sources import get_cell, get_cells, join_code, parse_cells

COURIER = ROOT.parent / "01_transport.ipynb"
ROVERS = ROOT.parent / "02_rovers.ipynb"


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


def run_notebook(path: Path, folder: Path) -> list[str]:
    """Save files in a temporary folder and skip the Jupyter display."""
    names: dict[str, object] = {}
    display = patch("matplotlib.pyplot.switch_backend")
    outputs = patch("evidence.OUTPUTS", folder)
    with chdir(ROOT.parent), display, outputs:
        return [run_cell(cell, names) for cell in list_code_cells(path)]

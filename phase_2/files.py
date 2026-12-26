"""Write tables, settings and figures to disk."""
import csv
import json
from pathlib import Path

from matplotlib.figure import Figure

from artifacts import Record
from plot_style import DPI
from settings import Json


def write_table(path: Path, rows: tuple[Record, ...]) -> None:
    with path.open("w", newline="", encoding="utf8") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(rows[0]._fields)
        writer.writerows(rows)


def write_json(path: Path, data: Json) -> None:
    text = json.dumps(data, indent=2) + "\n"
    path.write_text(text, encoding="utf8", newline="\n")


def save_figure(path: Path, figure: Figure) -> None:
    figure.savefig(path, dpi=DPI)

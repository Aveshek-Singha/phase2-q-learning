"""Check saved tables, settings and figures in a temporary folder."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from matplotlib.figure import Figure

from files import save_figure, write_json, write_table
from journey import Summary


class Files(TestCase):
    def test_table_has_a_header_and_one_line_per_row(self) -> None:
        with TemporaryDirectory() as folder:
            path = Path(folder) / "table.csv"
            write_table(path, (Summary(0, 9, 1, 10, 0),) * 2)
            lines = path.read_text(encoding="utf8").splitlines()
        self.assertEqual(lines[0], ",".join(Summary._fields))
        self.assertEqual(lines[1:], ["0,9,1,10,0"] * 2)

    def test_table_lines_end_alike_on_every_system(self) -> None:
        with TemporaryDirectory() as folder:
            path = Path(folder) / "table.csv"
            write_table(path, (Summary(0, 9, 1, 10, 0),))
            self.assertEqual(path.read_bytes().count(b"\n"), 2)
            self.assertNotIn(b"\r", path.read_bytes())

    def test_json_keeps_its_values(self) -> None:
        with TemporaryDirectory() as folder:
            path = Path(folder) / "data.json"
            write_json(path, {"seed": 17, "rates": [0.25, 0.95]})
            data = json.loads(path.read_bytes())
        self.assertEqual(data, {"seed": 17, "rates": [0.25, 0.95]})

    def test_json_lines_end_alike_on_every_system(self) -> None:
        with TemporaryDirectory() as folder:
            path = Path(folder) / "data.json"
            write_json(path, {"seed": 17})
            self.assertEqual(path.read_bytes(), b'{\n  "seed": 17\n}\n')

    def test_figure_is_saved_as_png(self) -> None:
        with TemporaryDirectory() as folder:
            path = Path(folder) / "figure.png"
            save_figure(path, Figure())
            self.assertTrue(path.read_bytes().startswith(b"\x89PNG"))

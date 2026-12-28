"""Check the exact text of saved tables and settings."""
from files import write_json, write_table
from tests.folders import FolderCase
from training import Tally


class Files(FolderCase):
    def test_table_has_a_header_and_one_line_for_each_row(self) -> None:
        write_table(self.folder, (Tally(), Tally(steps=4, loss=0.5)))
        header = b"steps,collisions,deliveries,cut_offs,updates,loss\n"
        lines = b"0,0,0,0,0,0.0\n4,0,0,0,0,0.5\n"
        self.assertEqual(self.folder.read_bytes(), header + lines)

    def test_json_is_indented_and_ends_with_a_new_line(self) -> None:
        write_json(self.folder, {"seed": 17})
        text = self.folder.read_bytes()
        self.assertEqual(text, b'{\n  "seed": 17\n}\n')

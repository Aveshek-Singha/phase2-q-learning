"""Check the exact text of saved tables and settings."""
from artifacts import ScoreRow
from files import read_table, write_json, write_table
from shuttle import Place
from tests.folders import FolderCase
from training import Tally


class Files(FolderCase):
    def test_table_has_a_header_and_one_line_for_each_row(self) -> None:
        write_table(self.folder, (Tally(), Tally(steps=4, loss=0.5)))
        header = b"steps,collisions,deliveries,rewards,cut_offs,updates,loss\n"
        lines = b"0,0,0,0,0,0,0.0\n4,0,0,0,0,0,0.5\n"
        self.assertEqual(self.folder.read_bytes(), header + lines)

    def test_table_can_be_read_again(self) -> None:
        """Equal texts would not show that the types are back."""
        rows = (ScoreRow(501, Place.DROPOFF, 9, 8, 7, 6, 1, 0),)
        write_table(self.folder, rows)
        read = read_table(self.folder, ScoreRow)
        self.assertEqual(read, rows)
        self.assertIs(read[0].start, Place.DROPOFF)

    def test_json_is_indented_and_ends_with_a_new_line(self) -> None:
        write_json(self.folder, {"seed": 17})
        text = self.folder.read_bytes()
        self.assertEqual(text, b'{\n  "seed": 17\n}\n')

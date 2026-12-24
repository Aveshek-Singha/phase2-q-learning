from unittest import TestCase

from directions import CARDINAL, EIGHT, MOVES, WAIT
from grid import shift


class Movement(TestCase):
    def test_cardinals_and_diagonals(self) -> None:
        actual = tuple(shift(4, delta, 3) for delta in EIGHT)
        self.assertEqual(actual, (1, 7, 3, 5, 2, 0, 8, 6))

    def test_wall_keeps_position(self) -> None:
        self.assertEqual(shift(0, (-1, 0), 5), 0)

    def test_diagonal_cannot_slide_along_an_edge(self) -> None:
        self.assertEqual(shift(1, (-1, 1), 3), 1)
        self.assertEqual(shift(7, (1, -1), 3), 7)

    def test_horizontal_moves_never_wrap_rows(self) -> None:
        self.assertEqual(shift(2, (0, 1), 3), 2)
        self.assertEqual(shift(3, (0, -1), 3), 3)

    def test_rover_moves_and_wait(self) -> None:
        self.assertEqual(MOVES[:WAIT], CARDINAL)
        self.assertEqual(len(MOVES), 5)
        self.assertEqual(MOVES[WAIT], (0, 0))
        self.assertEqual(shift(12, MOVES[WAIT], 5), 12)

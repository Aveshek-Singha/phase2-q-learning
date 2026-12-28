"""Check the numbers that the network receives."""
from itertools import permutations
from math import sqrt
from unittest import TestCase

from brain import FEATURES, Features
from directions import Direction
from encoding import encode, physical, rotate, rotations
from movement import shift
from rules import CELLS
from shuttle import Observation
from tests.scenes import EMPTY, LOADED

# The courier stands in row 1, column 3. A is cell 10 and B is cell 14.
WITH_ITEM = Observation(8, pickup=10, dropoff=14, has_item=LOADED)


def list_codes() -> tuple[Features, ...]:
    """Encode every cell for all pairs of different locations."""
    return tuple(
        encode(Observation(cell, pickup, dropoff, LOADED))
        for pickup, dropoff in permutations(range(CELLS), 2)
        for cell in range(CELLS)
    )


class Encoding(TestCase):
    def test_item_leads_to_b(self) -> None:
        expected = 0.5, 0.5, 0, 1, -0.125, 0.125, 0.05
        self.assertEqual(encode(WITH_ITEM), expected)

    def test_no_item_leads_to_a(self) -> None:
        expected = -0.5, sqrt(0.75), 0, 1, 0.125, -0.125, 0
        code = encode(WITH_ITEM._replace(has_item=EMPTY))
        self.assertEqual(code, expected)

    def test_swapping_ends_preserves_geometry(self) -> None:
        back = Observation(8, pickup=14, dropoff=10, has_item=EMPTY)
        self.assertEqual(encode(back)[:-1], encode(WITH_ITEM)[:-1])
        self.assertNotEqual(encode(back)[-1], encode(WITH_ITEM)[-1])

    def test_only_four_rotations_share_each_code(self) -> None:
        self.assertEqual(len(set(list_codes())), 600 * 25 // 4)

    def test_numbers_stay_small(self) -> None:
        codes = list_codes()
        self.assertEqual({len(code) for code in codes}, {FEATURES})
        self.assertEqual(max(map(max, codes)), 1)
        self.assertEqual(min(map(min, codes)), -1)

    def test_direction_matches_rotated_board(self) -> None:
        for end in (2, 10, 14, 22):
            obs = Observation(8, 12, end, True)
            for direction in Direction:
                self.check_rotation(obs, direction)

    def check_rotation(self, obs: Observation, direction: Direction) -> None:
        cell = shift(obs.cell, physical(obs, direction))
        start = obs.cell
        for _ in range(rotations(obs)):
            start, cell = rotate(start), rotate(cell)
        self.assertEqual(shift(start, direction), cell)

    def test_invalid_endpoints(self) -> None:
        with self.assertRaises(ValueError):
            encode(Observation(0, 1, 1, False))

"""Check the numbers that the network receives."""
from itertools import permutations
from unittest import TestCase

from brain import FEATURES, Features
from directions import Direction
from encoding import encode, physical, rotate_by, rotations
from movement import shift
from rules import CELLS, CENTER, LAYOUTS
from shuttle import Observation
from tests.encoding_cases import (
    BACK, CARDINAL_ENDS, EMPTY_CODE, LOADED_CODE, WITH_ITEM,
)
from tests.scenes import EMPTY, LOADED


def list_codes() -> tuple[Features, ...]:
    """Encode every cell for all pairs of different locations."""
    return tuple(
        encode(Observation(cell, pickup, dropoff, LOADED))
        for pickup, dropoff in permutations(range(CELLS), 2)
        for cell in range(CELLS)
    )


class Encoding(TestCase):
    def test_item_leads_to_b(self) -> None:
        self.assertEqual(encode(WITH_ITEM), LOADED_CODE)

    def test_no_item_leads_to_a(self) -> None:
        code = encode(WITH_ITEM._replace(has_item=EMPTY))
        self.assertEqual(code, EMPTY_CODE)

    def test_swapping_ends_preserves_geometry(self) -> None:
        self.assertEqual(encode(BACK)[:-1], encode(WITH_ITEM)[:-1])
        self.assertNotEqual(encode(BACK)[-1], encode(WITH_ITEM)[-1])

    def test_only_four_rotations_share_each_code(self) -> None:
        expected = LAYOUTS * CELLS // len(Direction)
        self.assertEqual(len(set(list_codes())), expected)

    def test_numbers_stay_small(self) -> None:
        codes = list_codes()
        self.assertEqual({len(code) for code in codes}, {FEATURES})
        self.assertEqual(max(map(max, codes)), 1)
        self.assertEqual(min(map(min, codes)), -1)

    def test_direction_matches_rotated_board(self) -> None:
        for end in CARDINAL_ENDS:
            obs = WITH_ITEM._replace(pickup=CENTER, dropoff=end)
            for direction in Direction:
                self.check_rotation(obs, direction)

    def check_rotation(self, obs: Observation, direction: Direction) -> None:
        cell = shift(obs.cell, physical(obs, direction))
        count = rotations(obs)
        start = rotate_by(obs.cell, count)
        self.assertEqual(shift(start, direction), rotate_by(cell, count))

    def test_invalid_endpoints(self) -> None:
        with self.assertRaises(ValueError):
            encode(WITH_ITEM._replace(dropoff=WITH_ITEM.pickup))

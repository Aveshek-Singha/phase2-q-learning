"""Check the numbers that the network receives."""
from itertools import permutations
from unittest import TestCase

from brain import FEATURES, Features
from encoding import encode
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
        expected = 0.25, 0.25, 0, 1, -0.25, 0.25
        self.assertEqual(encode(WITH_ITEM), expected)

    def test_no_item_leads_to_a(self) -> None:
        expected = 0.25, -0.75, 0, -1, -0.25, 0.25
        code = encode(WITH_ITEM._replace(has_item=EMPTY))
        self.assertEqual(code, expected)

    def test_both_trips_share_one_description(self) -> None:
        back = Observation(8, pickup=14, dropoff=10, has_item=EMPTY)
        self.assertEqual(encode(back), encode(WITH_ITEM))

    def test_every_situation_has_its_own_code(self) -> None:
        self.assertEqual(len(set(list_codes())), 600 * 25)

    def test_numbers_stay_small(self) -> None:
        codes = list_codes()
        self.assertEqual({len(code) for code in codes}, {FEATURES})
        self.assertEqual(max(map(max, codes)), 1)
        self.assertEqual(min(map(min, codes)), -1)

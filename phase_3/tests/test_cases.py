"""Check that the test covers every possible start once."""
from collections import Counter
from unittest import TestCase

from cases import list_cases, list_layouts
from shuttle import Layout, Place


class Starts(TestCase):
    def test_every_layout_occurs_once(self) -> None:
        layouts = list_layouts()
        self.assertEqual(len(layouts), 600)
        self.assertEqual(len(set(layouts)), 600)
        self.assertTrue(all(first != second for first, second in layouts))
        self.assertIn(Layout(pickup=24, dropoff=0), layouts)

    def test_every_layout_has_all_sixteen_starts(self) -> None:
        cases = list_cases()
        counts = Counter(case.layout for case in cases)
        self.assertEqual(len(set(cases)), 9_600)
        self.assertEqual(set(counts.values()), {16})

    def test_every_courier_starts_at_b_in_half_of_the_cases(self) -> None:
        columns = zip(*(case.places for case in list_cases()), strict=True)
        counts = [column.count(Place.DROPOFF) for column in columns]
        self.assertEqual(counts, [4_800] * 4)

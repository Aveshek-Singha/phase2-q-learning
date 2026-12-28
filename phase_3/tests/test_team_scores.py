"""Require the top individual-turn score for every recorded group."""
from itertools import product
from unittest import TestCase

from artifacts import FINAL_RUN, Artifact
from exam import SEEDS
from files import read_table
from rules import LAYOUTS, MAX_MOVES, SHARE_LEVELS
from team_models import ALL_STARTS, TeamRow
from tests.team_cases import ALL_CASES, GROUPS


def recorded_scores() -> tuple[TeamRow, ...]:
    return read_table(FINAL_RUN / Artifact.TEAM_SCORES, TeamRow)


class TeamResults(TestCase):
    def test_all_four_exceed_top_threshold(self) -> None:
        rows = recorded_scores()
        keys = [(row.seed, row.start) for row in rows]
        self.assertCountEqual(keys, product(SEEDS, GROUPS))
        for row in rows:
            with self.subTest(seed=row.seed, start=row.start):
                self.check_group(row)

    def check_group(self, row: TeamRow) -> None:
        expected = ALL_CASES if row.start == ALL_STARTS else LAYOUTS
        self.assertEqual(row.cases, expected)
        self.assertEqual(row.passed + row.collided + row.late, expected)
        self.assertGreater(row.quick / expected, max(SHARE_LEVELS))
        self.assertLessEqual(row.quick, row.passed)
        self.assertIn(row.maximum, range(1, MAX_MOVES + 1))

    def test_maximum_matches_quick_count(self) -> None:
        rows = recorded_scores()
        for row in rows:
            is_under_limit = row.maximum < MAX_MOVES
            self.assertEqual(is_under_limit, row.quick == row.passed)

    def test_exactly_top_threshold_fails(self) -> None:
        rows = recorded_scores()
        for row in rows:
            boundary = round(row.cases * max(SHARE_LEVELS))
            limit = row._replace(quick=boundary, maximum=MAX_MOVES)
            with self.assertRaises(AssertionError):
                self.check_group(limit)

"""Check the count of lake entries with scripted policies."""
from unittest import TestCase

from chart_data import Usage
from fleet import Kind
from lake_usage import count_entries, measure_usage
from rover_eval import list_cases
from simulate import simulate, sum_activity
from survey import Activity
from tests.constants import FLEET
from tests.policies import AROUND, CAREFUL, CARELESS
from tests.studies import SHORT


class Entries(TestCase):
    def test_both_directions_count_and_stays_do_not(self) -> None:
        row = Activity(1, 2, 4, 8, stay_dry=16, stay_flooded=32)
        self.assertEqual(count_entries(row), Usage(dry=5, flooded=10))

    def test_careful_types_enter_in_opposite_states(self) -> None:
        west, north = measure_usage(FLEET, SHORT, CAREFUL)
        self.assertGreater(west.dry, 0)
        self.assertEqual(west.flooded, 0)
        self.assertGreater(north.flooded, 0)
        self.assertEqual(north.dry, 0)

    def test_going_around_never_enters(self) -> None:
        usages = measure_usage(FLEET, SHORT, AROUND)
        self.assertEqual(usages, (Usage(0, 0),) * 2)

    def test_all_test_runs_are_added_up(self) -> None:
        cases = list_cases(SHORT, FLEET.flip)
        runs = tuple(simulate(FLEET, CARELESS, case) for case in cases)
        rows = tuple(sum_activity(run, Kind.TYPE_B) for run in runs)
        dry = sum(row.out_dry + row.back_dry for row in rows)
        self.assertEqual(measure_usage(FLEET, SHORT, CARELESS)[1].dry, dry)

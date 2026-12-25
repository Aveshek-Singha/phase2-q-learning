"""Check test runs of good and bad scripted policies."""
from unittest import TestCase

from fleet import Kind
from mission import create_mission, create_world
from settings import ConfigurationError
from simulate import simulate
from survey import Activity
from tests.constants import FLEET
from tests.policies import AROUND, CAREFUL, CARELESS, IDLE, LINGERING
from tests.surveys import (
    DRY_START, FLOODED_START, PAIR, STILL, count_wrong, get_harm,
    list_activity, list_crossings, list_trips, run_case,
)
from training import Counts

TRIP = Activity(out_dry=1, back_dry=1, crossings=1, distance=8)


class HandWorked(TestCase):
    def test_careless_pair_collides_twice_in_a_dry_lake(self) -> None:
        survey = simulate(PAIR, CARELESS, STILL)
        harm = Counts(reward=-40, moves=16, collisions=2, hits=4)
        expected = harm._replace(deliveries_a=1, deliveries_b=1)
        self.assertEqual(survey.counts, expected)
        self.assertEqual(list_activity(survey), (TRIP, TRIP))

    def test_flood_also_harms_type_a_twice(self) -> None:
        case = STILL._replace(is_flooded=True)
        counts = simulate(PAIR, CARELESS, case).counts
        self.assertEqual((counts.reward, counts.soaked), (-80, 2))


class Policies(TestCase):
    def test_careful_rovers_cross_only_in_their_lake_state(self) -> None:
        for case in (DRY_START, FLOODED_START):
            survey = run_case(CAREFUL, case)
            self.assertEqual(count_wrong(survey), (0, 0))
            self.assertEqual(get_harm(survey), (0, 0))
            self.assertGreater(min(list_crossings(survey)), 0)

    def test_careless_rovers_enter_wrongly_and_collide(self) -> None:
        survey = run_case(CARELESS, DRY_START)
        self.assertGreater(min(count_wrong(survey)), 0)
        self.assertGreater(min(get_harm(survey)), 0)

    def test_staying_in_a_dry_lake_is_wrong_without_any_harm(self) -> None:
        survey = run_case(LINGERING, DRY_START)
        _, north = list_activity(survey)
        self.assertEqual(get_harm(survey), (0, 0))
        self.assertGreater(north.stay_dry, 0)
        self.assertEqual(count_wrong(survey), (0, north.stay_dry))

    def test_going_around_shows_no_harm_and_no_crossing(self) -> None:
        survey = run_case(AROUND, DRY_START)
        self.assertEqual(get_harm(survey), (0, 0))
        for row in list_activity(survey):
            self.assertGreater(row.detours, 0)
            route = Activity(detours=row.detours, distance=12 * row.detours)
            self.assertEqual(row, route)

    def test_idle_rovers_only_wait(self) -> None:
        survey = run_case(IDLE, DRY_START)
        waits = sum(row.waits for row in list_activity(survey))
        self.assertGreater(waits, 0)
        expected = Counts(reward=FLEET.wait * waits, moves=waits)
        self.assertEqual(survey.counts, expected)


class Conditions(TestCase):
    def test_run_keeps_the_fleet_and_its_launch_delays(self) -> None:
        mission = create_mission(FLEET._replace(seed=DRY_START.seed))
        slots = create_world(mission).slots
        survey = run_case(IDLE, DRY_START._replace(ticks=0))
        self.assertEqual(survey.world.slots, slots)
        kinds = tuple(track.kind for track in survey.tracks)
        self.assertEqual(kinds, tuple(slot.rover.kind for slot in slots))

    def test_only_one_type_crosses_a_lake_that_never_flips(self) -> None:
        for is_flooded in (False, True):
            case = STILL._replace(is_flooded=is_flooded, ticks=100)
            crossings = list_crossings(run_case(CAREFUL, case))
            self.assertGreater(crossings[Kind(is_flooded)], 0)
            self.assertEqual(min(crossings), 0)

    def test_case_sets_the_seed(self) -> None:
        first = run_case(CAREFUL, DRY_START)
        other = DRY_START._replace(seed=DRY_START.seed + 1)
        self.assertEqual(simulate(FLEET, CAREFUL, DRY_START), first)
        self.assertNotEqual(simulate(FLEET, CAREFUL, other), first)

    def test_every_delivery_is_one_trip(self) -> None:
        for policy in (CAREFUL, CARELESS, AROUND):
            survey = run_case(policy, FLOODED_START)
            _, _, west, north, *_ = survey.counts
            self.assertEqual(list_trips(survey), (west, north))

    def test_policy_must_cover_every_state(self) -> None:
        with self.assertRaisesRegex(ConfigurationError, "policy size"):
            simulate(FLEET, IDLE[1:], STILL)

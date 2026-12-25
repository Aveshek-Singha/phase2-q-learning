"""Check the route counts against short trips worked out by hand."""
from unittest import TestCase

from directions import WAIT
from fleet import Kind, Rover
from survey import Activity, Route
from tests.constants import DOWN, EMPTY, LEFT, LOADED, RIGHT
from tests.routes import (
    AROUND_BACK, BACK, BACKWARDS, DRY, FLOODED, OUT, SIDEWAYS, TURNING,
    follow, take_step,
)
from tracks import create_track

SHORE = Rover(Kind.TYPE_B, 7, EMPTY)
RETURNING = Rover(Kind.TYPE_B, 7, LOADED)
INSIDE = Rover(Kind.TYPE_B, 12, EMPTY)
ENTRY_CASES = (
    (DRY, SHORE, Activity(out_dry=1)),
    (FLOODED, SHORE, Activity(out_flooded=1)),
    (DRY, RETURNING, Activity(back_dry=1)),
    (FLOODED, RETURNING, Activity(back_flooded=1)),
)


class Trips(TestCase):
    def test_straight_trip_crosses_both_ways(self) -> None:
        track = follow(OUT + BACK)
        expected = Activity(out_dry=1, back_dry=1, crossings=1, distance=8)
        self.assertEqual(track.activity, expected)

    def test_next_trip_starts_on_the_pad(self) -> None:
        track = follow((OUT + BACK) * 2)
        self.assertEqual(track.route, Route(previous=11))
        expected = Activity(out_dry=2, back_dry=2, crossings=2, distance=16)
        self.assertEqual(track.activity, expected)

    def test_crossing_only_one_way_is_a_detour(self) -> None:
        track = follow(OUT + AROUND_BACK)
        expected = Activity(out_dry=1, detours=1, distance=10)
        self.assertEqual(track.activity, expected)

    def test_leaving_backwards_or_sideways_is_a_detour(self) -> None:
        trip = Activity(out_dry=1, back_dry=1, detours=1)
        for actions, distance in ((BACKWARDS, 12), (SIDEWAYS, 10)):
            activity = follow(actions + BACK).activity
            self.assertEqual(activity, trip._replace(distance=distance))

    def test_crossing_twice_on_the_way_out_is_a_detour(self) -> None:
        track = follow(TURNING + AROUND_BACK)
        expected = Activity(out_dry=2, detours=1, distance=16)
        self.assertEqual(track.activity, expected)

    def test_unfinished_trip_counts_only_its_entry(self) -> None:
        self.assertEqual(follow(OUT).activity, Activity(out_dry=1))


class Steps(TestCase):
    def test_waiting_in_the_lake_is_a_stay_and_no_entry(self) -> None:
        actions = (RIGHT, RIGHT, WAIT, WAIT, RIGHT, RIGHT, *BACK)
        expected = Activity(
            out_dry=1, back_dry=1, stay_dry=2, crossings=1, distance=8,
            waits=2,
        )
        self.assertEqual(follow(actions).activity, expected)

    def test_wall_adds_no_distance_and_no_wait(self) -> None:
        track = follow((LEFT, *OUT, *BACK))
        self.assertEqual(track.activity, follow(OUT + BACK).activity)

    def test_entries_are_split_by_load_and_lake(self) -> None:
        for scene, rover, expected in ENTRY_CASES:
            state = (rover, create_track(rover))
            _, track = take_step(scene, state, DOWN)
            self.assertEqual(track.activity, expected)

    def test_stays_are_split_by_lake_state(self) -> None:
        state = (INSIDE, create_track(INSIDE))
        _, dry = take_step(DRY, state, WAIT)
        _, flooded = take_step(FLOODED, state, WAIT)
        self.assertEqual(dry.activity, Activity(stay_dry=1, waits=1))
        self.assertEqual(flooded.activity, Activity(stay_flooded=1, waits=1))

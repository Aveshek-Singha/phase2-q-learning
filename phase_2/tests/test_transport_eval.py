"""Check the frozen policy test without any training."""
from unittest import TestCase

from journey import Check, Layout, PathState, Summary, Trip
from settings import LIMIT
from tests.constants import CASES, DOWN, DOWN_RIGHT, GOAL, GRID, STATES, UP
from tests.layouts import list_layouts, travel
from transport import is_delivered, reset
from transport_eval import (
    calculate_shortest, count_steps, evaluate, follow_policy, has_passed,
    is_distinct, select_distinct, summarize,
)

STUCK, DIAGONAL = (UP,) * STATES, (DOWN_RIGHT,) * STATES
LAYOUT = Layout(GRID, 12, 6)


class Following(TestCase):
    def test_policy_route_ends_at_delivery(self) -> None:
        policy = DIAGONAL
        trip = follow_policy(Trip(LAYOUT, reset(LAYOUT)), policy, LIMIT)
        self.assertEqual(trip.path, PathState((6, 12, 18, 24), 1, 22))

    def test_failed_route_stops_at_move_limit(self) -> None:
        trip = follow_policy(Trip(LAYOUT, reset(LAYOUT)), STUCK, LIMIT)
        self.assertEqual(count_steps(trip), LIMIT)
        self.assertFalse(is_delivered(*trip))

    def test_delivery_on_the_last_allowed_move_counts(self) -> None:
        policy = DIAGONAL
        start = Trip(LAYOUT, reset(LAYOUT))
        self.assertTrue(is_delivered(*follow_policy(start, policy, 3)))
        self.assertFalse(is_delivered(*follow_policy(start, policy, 2)))


class Coverage(TestCase):
    def test_every_start_and_item_pair_is_tested_once(self) -> None:
        trips = evaluate(STUCK, GRID)
        layouts = tuple(trip.layout for trip in trips)
        self.assertEqual(len(layouts), CASES)
        self.assertEqual(set(layouts), set(list_layouts()))

    def test_cases_stop_at_the_configured_limit(self) -> None:
        for limit in (LIMIT, LIMIT - 1):
            trips = evaluate(STUCK, GRID._replace(test_limit=limit))
            self.assertEqual(max(map(count_steps, trips)), limit)

    def test_distinct_cases_exclude_overlaps(self) -> None:
        check = select_distinct(Check(0, evaluate(STUCK, GRID)))
        self.assertEqual(len(check.trips), 24 * 23)
        self.assertTrue(all(is_distinct(trip.layout) for trip in check.trips))
        self.assertFalse(is_distinct(Layout(GRID, GOAL, 0)))
        self.assertFalse(is_distinct(Layout(GRID, 3, 3)))

    def test_one_failure_fails_the_check(self) -> None:
        done = Trip(LAYOUT, travel(LAYOUT, (DOWN_RIGHT,) * 3))
        lost = Trip(LAYOUT, reset(LAYOUT))
        self.assertTrue(has_passed(Check(500, (done, done))))
        self.assertFalse(has_passed(Check(500, (done, lost))))


class Measures(TestCase):
    def test_shortest_route_visits_the_item(self) -> None:
        self.assertEqual(calculate_shortest(Layout(GRID, 0, GOAL)), 8)
        self.assertEqual(calculate_shortest(Layout(GRID, 4, 0)), 8)
        self.assertEqual(calculate_shortest(Layout(GRID, GOAL, 23)), 1)

    def test_summary_counts_extra_steps_of_deliveries(self) -> None:
        fast = (DOWN_RIGHT,) * 3
        routes = (fast, (UP, DOWN) + fast, (UP,) * 6)
        trips = tuple(Trip(LAYOUT, travel(LAYOUT, route)) for route in routes)
        summary = summarize(Check(500, trips))
        self.assertEqual(summary, Summary(500, 3, 2, 6, 2))

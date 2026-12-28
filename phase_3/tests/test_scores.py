"""Check how the trips of many cases become scores."""
from itertools import product
from random import Random
from unittest import TestCase
from unittest.mock import patch

from exam import Outcome, Score, Trip
from scores import create_score, examine, select_trips
from shuttle import Place
from tests.detours import LOOP, SAME_ROW
from tests.routes import create_policy, list_known_cases

AT_A, AT_B = Place.PICKUP, Place.DROPOFF
TRIPS = (
    Trip(moves=6, steps=24, legs=2),
    Trip(moves=7, steps=25, legs=2),
    Trip(moves=7, steps=26, legs=2),
    Trip(moves=24, steps=96, legs=2),
    Trip(moves=25, steps=97, legs=2),
    Trip(moves=3, steps=10, legs=1, collisions=2),
    Trip(moves=25, steps=100, legs=1),
    Trip(moves=25, steps=100),
)
MIXED = Score(cases=8, passed=5, quick=4, shared=2, collided=1, late=2)
SOLVED = Score(cases=8, passed=8, quick=8, shared=0, collided=0, late=0)


class Scores(TestCase):
    def test_every_ending_has_its_own_count(self) -> None:
        self.assertEqual(create_score(TRIPS), MIXED)


class Selection(TestCase):
    def test_only_the_measured_courier_counts(self) -> None:
        cases = list_known_cases()
        trips = tuple(Trip(moves=number) for number in range(16))
        numbers = [trip.moves for trip in select_trips(cases, trips, AT_B)]
        self.assertEqual(numbers, [*range(8, 16)])
        self.assertEqual(select_trips(cases, trips, AT_A), trips[:8])


class Examination(TestCase):
    def test_every_seed_draws_its_own_turn_orders(self) -> None:
        with patch("scores.run_case", return_value=Trip()) as run:
            examine(create_policy(LOOP), list_known_cases())
        streams = [call.args[1] for call in run.call_args_list[::16]]
        numbers = [stream.random() for stream in streams]
        expected = [Random(seed).random() for seed in (501, 502, 503)]
        self.assertEqual(numbers, expected)

    def test_every_seed_tests_both_starts(self) -> None:
        outcomes = examine(create_policy(LOOP), list_known_cases())
        pairs = product((501, 502, 503), (AT_A, AT_B))
        expected = [Outcome(seed, place, SOLVED) for seed, place in pairs]
        self.assertEqual([*outcomes], expected)

    def test_only_equal_starts_avoid_a_collision_on_one_row(self) -> None:
        outcomes = examine(create_policy(SAME_ROW), list_known_cases())
        for outcome in outcomes:
            self.assertEqual(outcome.score.passed, 1)
            self.assertEqual(outcome.score.collided, 7)

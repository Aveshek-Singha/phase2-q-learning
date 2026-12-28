"""Check round trips with policies that are easy to follow by hand."""
from random import Random
from unittest import TestCase

from exam import Case, Trip
from shuttle import Action, Courier, Place
from tests.detours import LOOP, SAME_ROW, STUCK, Turns
from tests.routes import create_policy
from tests.scenes import (
    AWAY, EAST, EMPTY, LAYOUT, OUTBOUND, RETURNING, WEST, place_couriers,
)
from trials import count_step, run_case
from turns import make_step

AT_A, AT_B = Place.PICKUP, Place.DROPOFF
BOTH_WAYS = AT_B, AT_A, AT_A, AT_A


def start(turns: Turns, *places: Place) -> Trip:
    case = Case(LAYOUT, places)
    return run_case(create_policy(turns), Random(17), case)


class Trips(TestCase):
    def test_round_trip_from_both_locations(self) -> None:
        """Six moves lead from B to A and four from A to B."""
        for place in Place:
            trip = start(LOOP, *(place,) * 4)
            self.assertEqual((trip.moves, trip.legs), (10, 2))
            self.assertEqual(trip.collisions, 0)
            self.assertIn(trip.steps, range(37, 41))

    def test_loop_avoids_couriers_on_the_way_back(self) -> None:
        trip = start(LOOP, *BOTH_WAYS)
        self.assertEqual((trip.moves, trip.collisions), (10, 0))

    def test_collision_ends_the_trip(self) -> None:
        """Both groups need two moves to the middle of the row."""
        trip = start(SAME_ROW, *BOTH_WAYS)
        self.assertEqual((trip.moves, trip.legs), (2, 0))
        self.assertGreater(trip.collisions, 0)

    def test_late_courier_stops_after_25_moves(self) -> None:
        trip = start(STUCK, *(AT_B,) * 4)
        self.assertEqual(trip, Trip(moves=25, steps=100))

    def test_turn_orders_do_not_depend_on_the_policy(self) -> None:
        first, second = Random(17), Random(17)
        case = Case(LAYOUT, BOTH_WAYS)
        run_case(create_policy(SAME_ROW), first, case)
        run_case(create_policy(STUCK), second, case)
        self.assertEqual(first.random(), second.random())


class Counts(TestCase):
    def test_wrong_way_is_only_a_move(self) -> None:
        step = make_step(place_couriers(AWAY), Action(0, EAST))
        self.assertEqual(count_step(Trip(), step), Trip(moves=1, steps=1))

    def test_pickup_and_delivery_finish_a_leg(self) -> None:
        near_b = place_couriers(AWAY._replace(cell=13))
        near_a = place_couriers(Courier(11, EMPTY))
        delivery = make_step(near_b, Action(0, EAST))
        pickup = make_step(near_a, Action(0, WEST))
        self.assertEqual(count_step(Trip(), delivery).legs, 1)
        self.assertEqual(count_step(Trip(), pickup).legs, 1)

    def test_other_couriers_add_only_steps_and_collisions(self) -> None:
        world = place_couriers(AWAY, OUTBOUND, RETURNING)
        step = make_step(world, Action(1, EAST))
        self.assertEqual(count_step(Trip(), step), Trip(steps=1, collisions=1))
        near = place_couriers(AWAY, AWAY._replace(cell=13))
        delivery = make_step(near, Action(1, EAST))
        self.assertEqual(count_step(Trip(), delivery), Trip(steps=1))

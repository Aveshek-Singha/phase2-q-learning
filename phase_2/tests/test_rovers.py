"""Check the movement, sample and state number of one rover."""
from itertools import product
from unittest import TestCase

from directions import MOVES, WAIT
from fleet import Kind, Rover
from rovers import (
    check_policy, count_states, create_rover, encode_rover, has_collected,
    has_delivered, move_rover,
)
from settings import ConfigurationError
from tests.constants import (
    CELLS, DOWN, EMPTY, FLEET, LEFT, LOADED, RIGHT, UP,
)

PICKUPS = (
    (Rover(Kind.TYPE_A, 13, EMPTY), RIGHT),
    (Rover(Kind.TYPE_B, 17, EMPTY), DOWN),
)
DELIVERIES = (
    (Rover(Kind.TYPE_A, 11, LOADED), LEFT),
    (Rover(Kind.TYPE_B, 7, LOADED), UP),
)
# Each rover enters a pad or site of the other type.
VISITS = (
    (Rover(Kind.TYPE_A, 17, EMPTY), DOWN),
    (Rover(Kind.TYPE_A, 7, LOADED), UP),
    (Rover(Kind.TYPE_B, 13, EMPTY), RIGHT),
    (Rover(Kind.TYPE_B, 11, LOADED), LEFT),
)


class Movement(TestCase):
    def test_each_type_starts_empty_on_its_own_pad(self) -> None:
        rovers = tuple(create_rover(FLEET, kind) for kind in Kind)
        west = Rover(Kind.TYPE_A, 10, EMPTY)
        north = Rover(Kind.TYPE_B, 2, EMPTY)
        self.assertEqual(rovers, (west, north))

    def test_four_directions_and_wait(self) -> None:
        rover = Rover(Kind.TYPE_A, 6, EMPTY)
        moves = (move_rover(FLEET, rover, act) for act in range(len(MOVES)))
        cells = tuple(move.end.cell for move in moves)
        self.assertEqual(cells, (1, 11, 5, 7, 6))

    def test_wall_keeps_position(self) -> None:
        rover = Rover(Kind.TYPE_A, 10, EMPTY)
        self.assertEqual(move_rover(FLEET, rover, LEFT).end, rover)

    def test_unknown_actions_rejected(self) -> None:
        for action in (-1, len(MOVES)):
            with self.assertRaisesRegex(ConfigurationError, "rover action"):
                move_rover(FLEET, create_rover(FLEET, Kind.TYPE_A), action)


class Samples(TestCase):
    def test_pickup_happens_on_own_site(self) -> None:
        for rover, action in PICKUPS:
            move = move_rover(FLEET, rover, action)
            self.assertTrue(move.end.has_sample)
            self.assertTrue(has_collected(move))
            self.assertFalse(has_delivered(move))

    def test_delivery_happens_on_own_pad(self) -> None:
        for rover, action in DELIVERIES:
            move = move_rover(FLEET, rover, action)
            self.assertFalse(move.end.has_sample)
            self.assertTrue(has_delivered(move))
            self.assertFalse(has_collected(move))

    def test_places_of_the_other_type_change_nothing(self) -> None:
        for rover, action in VISITS:
            end = move_rover(FLEET, rover, action).end
            self.assertEqual(end.has_sample, rover.has_sample)

    def test_waiting_on_the_site_collects_nothing_new(self) -> None:
        move = move_rover(FLEET, Rover(Kind.TYPE_A, 14, LOADED), WAIT)
        self.assertTrue(move.end.has_sample)
        self.assertFalse(has_collected(move))


def list_states() -> tuple[int, ...]:
    flags = (False, True)
    return tuple(
        encode_rover(FLEET, Rover(kind, cell, has_sample), is_flooded)
        for kind, cell in product(Kind, range(CELLS))
        for has_sample, is_flooded in product(flags, flags)
    )


class State(TestCase):
    def test_every_observation_has_its_own_number(self) -> None:
        self.assertEqual(count_states(FLEET), 200)
        self.assertEqual(sorted(list_states()), list(range(200)))

    def test_policy_needs_exactly_one_action_per_state(self) -> None:
        check_policy(FLEET, (WAIT,) * 200)
        for size in (199, 201):
            with self.assertRaisesRegex(ConfigurationError, "policy size"):
                check_policy(FLEET, (WAIT,) * size)

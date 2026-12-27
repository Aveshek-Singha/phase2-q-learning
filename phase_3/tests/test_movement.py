"""Check steps, walls and the automatic pickup and delivery."""
from typing import cast
from unittest import TestCase

from directions import Direction
from movement import has_collected, has_delivered, move_courier, shift
from settings import ConfigurationError
from shuttle import Action, Courier
from tests.scenes import EAST, EMPTY, LOADED, WEST, place_couriers, play

CORNERS = (0, 4, 20, 24)


def list_steps(cell: int) -> tuple[int, ...]:
    """Cells to the north, south, east and west."""
    return tuple(shift(cell, direction) for direction in Direction)


class Steps(TestCase):
    def test_there_are_four_moves_and_no_wait(self) -> None:
        names = tuple(direction.name for direction in Direction)
        self.assertEqual(names, ("NORTH", "SOUTH", "EAST", "WEST"))

    def test_middle_cell(self) -> None:
        self.assertEqual(list_steps(12), (7, 17, 13, 11))

    def test_walls_keep_the_cell(self) -> None:
        steps = tuple(map(list_steps, CORNERS))
        expected = (0, 5, 1, 0), (4, 9, 4, 3), (15, 20, 21, 20)
        self.assertEqual(steps, (*expected, (19, 24, 24, 23)))


class Requests(TestCase):
    def assert_refused(self, action: Action, reason: str) -> None:
        with self.assertRaisesRegex(ConfigurationError, reason):
            move_courier(place_couriers(), action)

    def test_unknown_courier_is_refused(self) -> None:
        for mover in (-1, 4):
            self.assert_refused(Action(mover, EAST), "courier number")

    def test_unknown_direction_is_refused(self) -> None:
        wrong = cast(Direction, len(Direction))
        self.assert_refused(Action(0, wrong), "direction")


class Loads(TestCase):
    def test_pickup_at_a(self) -> None:
        world = place_couriers(Courier(11, EMPTY))
        move = play(world, WEST).move
        self.assertEqual(move.end, Courier(10, LOADED))
        self.assertTrue(has_collected(move))
        self.assertFalse(has_delivered(move))

    def test_delivery_at_b(self) -> None:
        world = place_couriers(Courier(13, LOADED))
        move = play(world, EAST).move
        self.assertEqual(move.end, Courier(14, EMPTY))
        self.assertTrue(has_delivered(move))
        self.assertFalse(has_collected(move))

    def test_other_location_changes_nothing(self) -> None:
        loaded = place_couriers(Courier(11, LOADED))
        empty = place_couriers(Courier(13, EMPTY))
        ends = play(loaded, WEST).move.end, play(empty, EAST).move.end
        self.assertEqual(ends, (Courier(10, LOADED), Courier(14, EMPTY)))

    def test_load_stays_between_the_locations(self) -> None:
        for has_item in (LOADED, EMPTY):
            world = place_couriers(Courier(12, has_item))
            move = play(world, Direction.NORTH).move
            self.assertEqual(move.end, Courier(7, has_item))
            self.assertFalse(has_collected(move))
            self.assertFalse(has_delivered(move))

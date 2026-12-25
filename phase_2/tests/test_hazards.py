"""Check collisions, water damage and rewards worked out by hand."""
from unittest import TestCase

from directions import WAIT
from fleet import Conditions, Harm, Kind, Move, Rover
from hazards import find_harm, has_collision, score_move, score_moves
from rovers import move_rover
from tests.constants import DOWN, EMPTY, FLEET, LOADED, RIGHT, UP
from tests.worlds import list_rewards

DRY = Conditions(is_flooded=False, has_collision=False)
FLOODED = DRY._replace(is_flooded=True)
SAFE = Harm(has_collision=False, has_water=False)


def move_from(kind: Kind, cell: int, action: int) -> Move:
    return move_rover(FLEET, Rover(kind, cell, EMPTY), action)


WEST_IN = move_from(Kind.TYPE_A, 11, RIGHT)
NORTH_IN = move_from(Kind.TYPE_B, 7, DOWN)
WEST_OUT = move_from(Kind.TYPE_A, 12, RIGHT)
WEST_STAY = move_from(Kind.TYPE_A, 12, WAIT)
NORTH_STAY = move_from(Kind.TYPE_B, 12, WAIT)


class Collision(TestCase):
    def test_types_collide_in_any_order(self) -> None:
        self.assertTrue(has_collision(FLEET, (WEST_IN, NORTH_IN)))
        self.assertTrue(has_collision(FLEET, (NORTH_IN, WEST_IN)))

    def test_staying_rover_is_hit_by_an_entering_one(self) -> None:
        self.assertTrue(has_collision(FLEET, (WEST_STAY, NORTH_IN)))
        self.assertTrue(has_collision(FLEET, (WEST_IN, NORTH_STAY)))

    def test_same_type_never_collides(self) -> None:
        self.assertFalse(has_collision(FLEET, (WEST_IN, WEST_STAY)))
        self.assertFalse(has_collision(FLEET, (NORTH_IN, NORTH_STAY)))

    def test_leaving_as_the_other_enters_is_safe(self) -> None:
        self.assertFalse(has_collision(FLEET, (WEST_OUT, NORTH_IN)))

    def test_types_share_other_cells_safely(self) -> None:
        moves = tuple(move_from(kind, 6, WAIT) for kind in Kind)
        self.assertFalse(has_collision(FLEET, moves))

    def test_waiting_for_launch_is_ignored(self) -> None:
        self.assertFalse(has_collision(FLEET, (None, NORTH_IN)))


class Water(TestCase):
    def test_flood_harms_type_a_on_entry_and_stay(self) -> None:
        for move in (WEST_IN, WEST_STAY):
            harm = find_harm(FLEET, move, FLOODED)
            self.assertEqual(harm, SAFE._replace(has_water=True))
            self.assertEqual(find_harm(FLEET, move, DRY), SAFE)

    def test_flood_never_harms_type_b(self) -> None:
        for move in (NORTH_IN, NORTH_STAY):
            self.assertEqual(find_harm(FLEET, move, FLOODED), SAFE)

    def test_leaving_a_flooded_lake_is_safe(self) -> None:
        self.assertEqual(find_harm(FLEET, WEST_OUT, FLOODED), SAFE)


class Payment(TestCase):
    def test_step_and_wait_costs(self) -> None:
        self.assertEqual(score_move(FLEET, WEST_IN, DRY).reward, -5)
        self.assertEqual(score_move(FLEET, WEST_STAY, DRY).reward, -3)
        self.assertEqual(score_move(FLEET, NORTH_IN, DRY).reward, -5)

    def test_pickup_and_delivery_include_the_step(self) -> None:
        pickup = move_rover(FLEET, Rover(Kind.TYPE_A, 13, EMPTY), RIGHT)
        delivery = move_rover(FLEET, Rover(Kind.TYPE_B, 7, LOADED), UP)
        self.assertEqual(score_move(FLEET, pickup, DRY).reward, 5)
        self.assertEqual(score_move(FLEET, delivery, DRY).reward, 45)

    def test_carrying_a_sample_pays_no_bonus(self) -> None:
        for kind, action in ((Kind.TYPE_A, RIGHT), (Kind.TYPE_B, UP)):
            move = move_rover(FLEET, Rover(kind, 16, LOADED), action)
            self.assertEqual(score_move(FLEET, move, DRY).reward, -5)

    def test_collision_charges_every_rover_inside(self) -> None:
        outside = move_from(Kind.TYPE_B, 6, WAIT)
        moves = (WEST_IN, NORTH_IN, WEST_STAY, outside, None)
        events = score_moves(FLEET, moves, is_flooded=False)
        self.assertEqual(list_rewards(events), (-25, -25, -23, -3, None))

    def test_type_a_pays_for_flood_and_collision_together(self) -> None:
        events = score_moves(FLEET, (WEST_IN, NORTH_IN), is_flooded=True)
        self.assertEqual(list_rewards(events), (-45, -25))

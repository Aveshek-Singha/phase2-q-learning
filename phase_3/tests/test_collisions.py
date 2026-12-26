"""Check which couriers a move hits and what both sides pay."""
from unittest import TestCase

from directions import Direction
from shuttle import Courier
from tests.scenes import (
    EAST, EMPTY, LOADED, OUTBOUND, RETURNING, WEST, place_couriers, play,
)

OUTSIDE_B = Courier(13, LOADED)


class Collisions(TestCase):
    def test_opposite_couriers_collide(self) -> None:
        turn = play(place_couriers(OUTBOUND, RETURNING), EAST)
        self.assertEqual(turn.hits, (1,))
        self.assertEqual(turn.rewards, (-11, -10, 0, 0))

    def test_empty_mover_collides_too(self) -> None:
        turn = play(place_couriers(RETURNING, OUTBOUND), WEST)
        self.assertEqual(turn.hits, (1,))

    def test_same_direction_shares_a_cell(self) -> None:
        ahead = Courier(12, LOADED)
        turn = play(place_couriers(OUTBOUND, ahead), EAST)
        self.assertEqual(turn.hits, ())
        self.assertEqual(turn.rewards, (-1, 0, 0, 0))

    def test_every_opponent_counts(self) -> None:
        crowd = OUTBOUND, RETURNING, Courier(12, LOADED), RETURNING
        turn = play(place_couriers(*crowd), EAST)
        self.assertEqual(turn.hits, (1, 3))
        self.assertEqual(turn.rewards, (-21, -10, 0, -10))

    def test_neighbors_do_not_collide(self) -> None:
        turn = play(place_couriers(OUTBOUND, RETURNING), Direction.NORTH)
        self.assertEqual(turn.hits, ())

    def test_wall_step_beside_an_opponent_counts_again(self) -> None:
        pair = Courier(2, LOADED), Courier(2, EMPTY)
        turn = play(place_couriers(*pair), Direction.NORTH)
        self.assertEqual(turn.hits, (1,))

    def test_leaving_an_opponent_is_safe(self) -> None:
        pair = Courier(12, LOADED), RETURNING
        self.assertEqual(play(place_couriers(*pair), EAST).hits, ())

    def test_both_locations_are_safe(self) -> None:
        for start, direction in (Courier(11, EMPTY), WEST), (OUTSIDE_B, EAST):
            end = play(place_couriers(start), direction).move.end
            opponent = Courier(end.cell, not end.has_item)
            turn = play(place_couriers(start, opponent), direction)
            self.assertEqual(turn.hits, ())
            self.assertEqual(turn.rewards, (9, 0, 0, 0))

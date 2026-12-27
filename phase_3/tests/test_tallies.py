"""Check what a turn, a result and an update add to the totals."""
from unittest import TestCase

from brain import Pending
from shuttle import Courier
from tallies import count_result, count_turn, count_update
from tests.lessons import EAST_CHOICE
from tests.scenes import (
    EAST, LOADED, OUTBOUND, RETURNING, WEST, place_couriers, play,
)
from training import Tally

EARLIER = Tally(7, 6, 5, 4, 3, 2.5)


class Counting(TestCase):
    def test_every_opponent_is_a_collision(self) -> None:
        turn = play(place_couriers(OUTBOUND, RETURNING, RETURNING), EAST)
        expected = EARLIER._replace(steps=8, collisions=8)
        self.assertEqual(count_turn(EARLIER, turn), expected)

    def test_only_a_delivery_counts_as_one(self) -> None:
        beside_b = place_couriers(Courier(13, LOADED))
        delivered = count_turn(EARLIER, play(beside_b, EAST))
        self.assertEqual(delivered, EARLIER._replace(steps=8, deliveries=6))
        collected = play(place_couriers(RETURNING._replace(cell=11)), WEST)
        self.assertEqual(count_turn(Tally(), collected), Tally(steps=1))

    def test_only_sums_below_the_range_are_cut_off(self) -> None:
        inside, below = Pending(EAST_CHOICE, -50), Pending(EAST_CHOICE, -51)
        self.assertEqual(count_result(EARLIER, inside), EARLIER)
        expected = EARLIER._replace(cut_offs=5)
        self.assertEqual(count_result(EARLIER, below), expected)

    def test_losses_add_up(self) -> None:
        expected = EARLIER._replace(updates=4, loss=4.0)
        self.assertEqual(count_update(EARLIER, 1.5), expected)

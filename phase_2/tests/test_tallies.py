"""Check the training counts against small scripted steps."""
from unittest import TestCase

from directions import WAIT
from fleet import Kind, Rover
from hazards import score_moves
from rovers import move_rover
from survey import Activity
from tallies import add_counts, count_events
from tests.constants import DOWN, EMPTY, FLEET, LEFT, LOADED, RIGHT, UP
from training import Counts

ENTRIES = (
    move_rover(FLEET, Rover(Kind.TYPE_A, 11, EMPTY), RIGHT),
    move_rover(FLEET, Rover(Kind.TYPE_A, 12, EMPTY), WAIT),
    move_rover(FLEET, Rover(Kind.TYPE_B, 7, EMPTY), DOWN),
)
WEST_TRIP = move_rover(FLEET, Rover(Kind.TYPE_A, 11, LOADED), LEFT)
NORTH_TRIP = move_rover(FLEET, Rover(Kind.TYPE_B, 7, LOADED), UP)


class Tally(TestCase):
    def test_one_collision_counts_every_rover_hit(self) -> None:
        counts = count_events(score_moves(FLEET, ENTRIES, is_flooded=True))
        expected = Counts(reward=-113, moves=3, collisions=1, hits=3, soaked=2)
        self.assertEqual(counts, expected)

    def test_deliveries_are_split_by_type(self) -> None:
        moves = (WEST_TRIP, NORTH_TRIP, NORTH_TRIP)
        counts = count_events(score_moves(FLEET, moves, is_flooded=False))
        expected = Counts(
            reward=135, moves=3, deliveries_a=1, deliveries_b=2,
        )
        self.assertEqual(counts, expected)

    def test_rovers_waiting_for_launch_are_left_out(self) -> None:
        self.assertEqual(count_events((None, None)), Counts())

    def test_counts_add_field_by_field(self) -> None:
        first, second = Counts(*range(7)), Counts(*range(10, 17))
        self.assertEqual(
            add_counts(first, second), Counts(10, 12, 14, 16, 18, 20, 22),
        )

    def test_route_counts_add_up_in_the_same_way(self) -> None:
        first, second = Activity(*range(10)), Activity(*range(20, 30))
        self.assertEqual(
            add_counts(first, second), Activity(*range(20, 40, 2)),
        )

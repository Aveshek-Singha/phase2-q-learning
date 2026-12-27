"""Check that rewards reach the choice that caused them."""
from unittest import TestCase

from brain import Choice, Pending, Transition
from directions import Direction
from pending import NOTHING, add_rewards, finish_pending, start_pending
from shuttle import Action
from tests.lessons import AFTER, EAST_CHOICE, SEEN
from tests.scenes import (
    EAST, OUTBOUND, RETURNING, REWARDS, place_couriers, play,
)
from turns import take_turn

NORTH_CHOICE = Choice(AFTER, Direction.NORTH)
WAITING = Pending(EAST_CHOICE, reward=-1)
# The same courier after one hit.
CHARGED = Pending(EAST_CHOICE, reward=-11)


class Collecting(TestCase):
    def test_nobody_has_a_result_at_the_start(self) -> None:
        self.assertEqual(NOTHING, (None, None, None, None))

    def test_rewards_go_to_their_couriers(self) -> None:
        pendings = WAITING, None, WAITING, None
        result = add_rewards(pendings, (-10, -10, 0, 5))
        self.assertEqual(result, (CHARGED, None, WAITING, None))

    def test_mover_starts_again_and_the_other_side_pays(self) -> None:
        turn = play(place_couriers(OUTBOUND, RETURNING), EAST)
        pendings = WAITING, WAITING, None, None
        result = start_pending(pendings, NORTH_CHOICE, turn)
        self.assertEqual(result[0], Pending(NORTH_CHOICE, reward=-11))
        self.assertEqual(result[1], CHARGED)
        self.assertEqual(result[2:], (None, None))

    def test_entry_belongs_to_the_mover(self) -> None:
        world = place_couriers(RETURNING, RETURNING, OUTBOUND)
        turn = take_turn(REWARDS, world, Action(2, EAST))
        pendings = WAITING, None, WAITING, WAITING
        result = start_pending(pendings, NORTH_CHOICE, turn)
        entry = Pending(NORTH_CHOICE, reward=-21)
        self.assertEqual(result, (CHARGED, None, entry, WAITING))


class Finishing(TestCase):
    def finish(self, reward: int) -> int:
        pending = Pending(EAST_CHOICE, reward)
        return finish_pending(pending, AFTER).reward

    def test_transition_keeps_every_part(self) -> None:
        expected = Transition(Choice(SEEN, EAST), reward=-1, following=AFTER)
        self.assertEqual(finish_pending(WAITING, AFTER), expected)

    def test_large_loss_is_cut_off(self) -> None:
        self.assertEqual(self.finish(-50), -50)
        self.assertEqual(self.finish(-91), -50)
        self.assertEqual(self.finish(9), 9)

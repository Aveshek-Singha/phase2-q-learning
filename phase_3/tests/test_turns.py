"""Check rewards, the order of turns and what a courier can see."""
from unittest import TestCase

from directions import Direction
from settings import ConfigurationError
from shuttle import Action, Courier, Observation, Scores
from tests.scenes import (
    AWAY, EAST, EMPTY, LOADED, OUTBOUND, PARKED, RETURNING, REWARDS, WEST,
    place_couriers, play,
)
from turns import make_step, observe, take_turn

AHEAD = Courier(12, LOADED)
# Different bonuses show which one was paid.
BONUSES = REWARDS._replace(pickup=7, delivery=9)


def pay(start: Courier, direction: Direction) -> Scores:
    world = place_couriers(start)
    return take_turn(BONUSES, world, Action(0, direction)).rewards


class Payment(TestCase):
    def test_bonus_includes_the_step(self) -> None:
        self.assertEqual(pay(Courier(11, EMPTY), WEST), (6, 0, 0, 0))
        self.assertEqual(pay(Courier(13, LOADED), EAST), (8, 0, 0, 0))

    def test_wall_costs_move_and_blocked_penalty(self) -> None:
        turn = play(place_couriers(Courier(0, LOADED)), WEST)
        self.assertEqual(turn.rewards, (-4, 0, 0, 0))


class Sequence(TestCase):
    def test_only_the_mover_changes(self) -> None:
        world = place_couriers(*PARKED, OUTBOUND)
        last = take_turn(REWARDS, world, Action(3, EAST)).world
        second = take_turn(REWARDS, last, Action(1, EAST)).world
        self.assertEqual(last.couriers, (*PARKED, AHEAD))
        moved = AWAY, Courier(21, LOADED), AWAY, AHEAD
        self.assertEqual(second, world._replace(couriers=moved))

    def test_move_records_both_ends(self) -> None:
        move = play(place_couriers(OUTBOUND), EAST).move
        self.assertEqual(move, (0, OUTBOUND, AHEAD))

    def test_step_equals_a_turn_without_rewards(self) -> None:
        world = place_couriers(OUTBOUND, RETURNING)
        move, hits, _, result = play(world, EAST)
        step = make_step(world, Action(0, EAST))
        self.assertEqual(step, (move, hits, result))
        self.assertEqual(hits, (1,))

    def test_reward_goes_to_the_mover(self) -> None:
        world = place_couriers(AWAY, RETURNING, OUTBOUND)
        turn = take_turn(REWARDS, world, Action(2, EAST))
        self.assertEqual(turn.rewards, (0, -10, -11, 0))


class Sight(TestCase):
    def test_unknown_courier_is_refused(self) -> None:
        for number in (-1, 4):
            with self.assertRaisesRegex(ConfigurationError, "number"):
                observe(place_couriers(), number)

    def test_own_cell_locations_and_load(self) -> None:
        world = place_couriers(OUTBOUND, RETURNING)
        expected = Observation(12, pickup=10, dropoff=14, has_item=EMPTY)
        self.assertEqual(observe(world, 1), expected)

    def test_other_couriers_stay_hidden(self) -> None:
        alone = place_couriers(OUTBOUND)
        crowded = place_couriers(OUTBOUND, RETURNING, RETURNING, RETURNING)
        self.assertEqual(observe(alone, 0), observe(crowded, 0))

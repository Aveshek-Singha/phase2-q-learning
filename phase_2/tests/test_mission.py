"""Check launches and the order of events within one fleet step."""
from unittest import TestCase

from directions import WAIT
from fleet import Kind, Rover, Stream, Turn, World
from mission import advance, create_mission, create_stream, create_world
from tests.constants import DOWN, EMPTY, FLEET, LEFT, RIGHT
from tests.worlds import (
    DRY_MEETING, DRY_WEST, RETURNING, delay_launch, list_floods,
    list_rewards, list_starts,
)

ALWAYS, NEVER = FLEET._replace(flip=1.0), FLEET._replace(flip=0.0)
MANY = 50


class Order(TestCase):
    def test_entry_is_judged_before_the_lake_floods(self) -> None:
        turn = advance(create_mission(ALWAYS), DRY_WEST, (RIGHT,))
        self.assertEqual(list_rewards(turn.events), (-5,))
        self.assertTrue(turn.world.is_flooded)

    def test_after_the_flood_only_staying_is_harmful(self) -> None:
        mission = create_mission(ALWAYS)
        first = advance(mission, DRY_WEST, (RIGHT,))
        for action, reward in ((RIGHT, -5), (WAIT, -23)):
            second = advance(mission, first.world, (action,))
            self.assertEqual(list_rewards(second.events), (reward,))

    def test_drying_afterwards_does_not_undo_the_harm(self) -> None:
        flooded = DRY_WEST._replace(is_flooded=True)
        turn = advance(create_mission(ALWAYS), flooded, (RIGHT,))
        self.assertEqual(list_rewards(turn.events), (-25,))
        self.assertFalse(turn.world.is_flooded)

    def test_rovers_move_together_and_meet_in_the_lake(self) -> None:
        turn = advance(create_mission(NEVER), DRY_MEETING, (RIGHT, DOWN))
        self.assertEqual(list_rewards(turn.events), (-25, -25))
        self.assertFalse(turn.world.is_flooded)

    def test_every_rover_needs_an_action(self) -> None:
        with self.assertRaises(ValueError):
            advance(create_mission(FLEET), DRY_MEETING, (RIGHT,))


class Launch(TestCase):
    def test_fleet_starts_on_its_pads_with_random_delays(self) -> None:
        mission = create_mission(FLEET._replace(per_type=MANY))
        slots = create_world(mission).slots
        places = tuple((slot.rover.kind, slot.rover.cell) for slot in slots)
        self.assertEqual(places, ((Kind.TYPE_A, 10), (Kind.TYPE_B, 2)) * MANY)
        self.assertEqual({slot.delay for slot in slots}, set(range(8)))

    def test_lake_can_start_dry_or_flooded(self) -> None:
        self.assertEqual(set(list_starts(per_type=1)), {False, True})

    def test_fleet_size_does_not_change_how_the_lake_starts(self) -> None:
        small, large = list_starts(per_type=1), list_starts(per_type=MANY)
        self.assertEqual(small, large)

    def test_rover_acts_only_after_its_delay(self) -> None:
        for delay in (2, 1):
            world = delay_launch(delay)
            turn = advance(create_mission(NEVER), world, (RIGHT,))
            self.assertEqual(turn, Turn((None,), delay_launch(delay - 1)))

    def test_delivery_draws_a_new_launch(self) -> None:
        world = World(is_flooded=False, slots=(RETURNING,) * MANY)
        turn = advance(create_mission(FLEET), world, (LEFT,) * MANY)
        rovers = {slot.rover for slot in turn.world.slots}
        self.assertEqual(rovers, {Rover(Kind.TYPE_A, 10, EMPTY)})
        delays = {slot.delay for slot in turn.world.slots}
        self.assertEqual(delays, set(range(8)))


class Seeds(TestCase):
    def test_same_seed_repeats_the_lake(self) -> None:
        runs = {list_floods(create_mission(FLEET), WAIT) for _ in range(2)}
        self.assertEqual(len(runs), 1)

    def test_seed_changes_the_lake(self) -> None:
        lakes = (FLEET, FLEET._replace(seed=FLEET.seed + 1))
        runs = {list_floods(create_mission(lake), WAIT) for lake in lakes}
        self.assertEqual(len(runs), len(lakes))

    def test_deliveries_do_not_change_the_lake(self) -> None:
        runs = {
            list_floods(create_mission(FLEET), action)
            for action in (WAIT, LEFT)
        }
        self.assertEqual(len(runs), 1)

    def test_streams_differ(self) -> None:
        draws = {create_stream(FLEET.seed, name).random() for name in Stream}
        self.assertEqual(len(draws), len(Stream))

"""Check the start of a run and the random order of the turns."""
from collections import Counter
from random import Random
from unittest import TestCase

from settings import ConfigurationError
from shuttle import Courier, Layout, Place, World
from starts import create_world, draw_movers, draw_order, draw_world
from tests.scenes import EMPTY, LAYOUT, LOADED

SEED = 17
DRAWS = 6_000
ALL_AT_A = (Place.PICKUP,) * 4


def list_loads(world: World) -> tuple[bool, ...]:
    return tuple(courier.has_item for courier in world.couriers)


class Creation(TestCase):
    def test_load_follows_the_start(self) -> None:
        places = Place.PICKUP, Place.PICKUP, Place.DROPOFF, Place.PICKUP
        at_a, at_b = Courier(10, LOADED), Courier(14, EMPTY)
        world = create_world(LAYOUT, places)
        self.assertEqual(world.layout, LAYOUT)
        self.assertEqual(world.couriers, (at_a, at_a, at_b, at_a))

    def assert_refused(self, layout: Layout, reason: str) -> None:
        with self.assertRaisesRegex(ConfigurationError, reason):
            create_world(layout, ALL_AT_A)

    def test_wrong_locations_are_refused(self) -> None:
        self.assert_refused(Layout(3, 3), "share a cell")
        self.assert_refused(Layout(-1, 3), "outside")
        self.assert_refused(Layout(3, 25), "outside")

    def test_exactly_four_couriers(self) -> None:
        for count in (3, 5):
            with self.assertRaisesRegex(ConfigurationError, "number"):
                create_world(LAYOUT, (Place.PICKUP,) * count)


class Draws(TestCase):
    def test_same_seed_repeats_the_draws(self) -> None:
        first, second = Random(SEED), Random(SEED)
        self.assertEqual(draw_world(first), draw_world(second))
        self.assertEqual(draw_order(first), draw_order(second))

    def test_every_round_has_one_turn_for_each_courier(self) -> None:
        movers = tuple(draw_movers(Random(SEED), rounds=3))
        random = Random(SEED)
        orders = [draw_order(random) for _ in range(3)]
        self.assertEqual(movers, (*orders[0], *orders[1], *orders[2]))

    def test_every_layout_and_start_can_occur(self) -> None:
        random = Random(SEED)
        worlds = tuple(draw_world(random) for _ in range(DRAWS))
        loads = set(map(list_loads, worlds))
        self.assertEqual(len({world.layout for world in worlds}), 600)
        self.assertEqual(len(loads), 16)

    def test_orders_are_complete_and_equally_likely(self) -> None:
        random = Random(SEED)
        counts = Counter(draw_order(random) for _ in range(DRAWS))
        self.assertEqual(len(counts), 24)
        self.assertEqual(set(map(len, map(set, counts))), {4})
        self.assertGreater(min(counts.values()), 200)
        self.assertLess(max(counts.values()), 300)

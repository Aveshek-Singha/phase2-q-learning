"""Check plans through space and time in a corridor."""
from unittest import TestCase

from search import find_path
from tests.corridors import (
    LIMITS, create_search, hide_from, list_columns, stand_at,
)


class Ways(TestCase):
    def test_nearest_food_without_a_ghost(self) -> None:
        problem = create_search(hide_from(0), 2, 0, 5)
        self.assertEqual(list_columns(problem), (2, 1, 0))

    def test_every_step_takes_one_tick(self) -> None:
        problem = create_search(hide_from(0), 2, 5)
        ticks = tuple(visit.tick for visit in find_path(problem).path)
        self.assertEqual(ticks, (0, 1, 2, 3))

    def test_estimate_leads_straight_to_the_food(self) -> None:
        result = find_path(create_search(hide_from(0), 2, 5))
        self.assertEqual(result.explored, result.path)

    def test_going_back_until_the_ghost_leaves(self) -> None:
        """The ghost leaves after tick 2. Two cells are used twice."""
        problem = create_search(stand_at(3)[:3] + hide_from(3), 0, 5)
        self.assertEqual(list_columns(problem), (0, 1, 0, 1, 2, 3, 4, 5))

    def test_no_way_past_a_ghost_that_stays(self) -> None:
        self.assertEqual(list_columns(create_search(stand_at(3), 0, 5)), ())

    def test_horizon_is_the_longest_plan(self) -> None:
        problem = create_search(hide_from(0), 0, 5)
        exact = problem._replace(limits=LIMITS._replace(horizon=5))
        short = problem._replace(limits=LIMITS._replace(horizon=4))
        self.assertEqual(list_columns(exact), (0, 1, 2, 3, 4, 5))
        self.assertEqual(list_columns(short), ())

    def test_horizon_counts_from_the_start(self) -> None:
        problem = create_search(hide_from(0), 0, 5)
        later = problem.start._replace(tick=9)
        limits = LIMITS._replace(horizon=5)
        moved = problem._replace(start=later, limits=limits)
        self.assertEqual(find_path(moved).path[-1].tick, 14)


class Traps(TestCase):
    # The ghost arrives at column 2 at tick 3 and stays. Column 0 then
    # has no way out, while columns 4 and 5 stay open.
    TRACK = hide_from(2)[:3] + stand_at(2)

    def test_food_in_a_trap_is_left_for_later(self) -> None:
        problem = create_search(self.TRACK, 2, 0, 5)
        self.assertEqual(list_columns(problem), (2, 3, 4, 5))

    def test_last_food_needs_no_way_out(self) -> None:
        problem = create_search(self.TRACK, 2, 0)
        self.assertEqual(list_columns(problem), (2, 1, 0))

    def test_escape_limit_decides(self) -> None:
        """No move after the food means that no trap is noticed."""
        problem = create_search(self.TRACK, 2, 0, 5)
        careless = problem._replace(limits=LIMITS._replace(escape=0))
        self.assertEqual(list_columns(careless), (2, 1, 0))

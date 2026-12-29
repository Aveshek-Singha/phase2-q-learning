"""Check safe steps and escapes in a corridor."""
from unittest import TestCase

from bounds import MOST_TICKS
from geometry import place_actor
from safety import has_escape, is_safe, list_safe_steps
from shapes import Point
from tests.corridors import CELLS, create_world, hide_from, stand_at
from world import Visit


def has_exit_route(column: int, moves: int, ghost: int) -> bool:
    world = create_world(stand_at(ghost))
    return has_escape(world, frozenset({Visit(CELLS[column], 0)}), moves)


class Steps(TestCase):
    def test_ghost_blocks_the_cells_next_to_it(self) -> None:
        """Actors are wider than a step, so neighbors overlap."""
        world = create_world(stand_at(3))
        steps = list_safe_steps(world, Visit(CELLS[1], 5))
        self.assertEqual(steps, (Visit(CELLS[0], 6),))

    def test_steps_follow_the_order_of_the_exits(self) -> None:
        steps = list_safe_steps(create_world(hide_from(3)), Visit(CELLS[1], 5))
        self.assertEqual(steps, (Visit(CELLS[2], 6), Visit(CELLS[0], 6)))

    def test_the_tick_decides(self) -> None:
        """The ghost leaves between tick 1 and tick 2."""
        world = create_world(stand_at(3)[:2] + hide_from(3))
        for tick, is_open in enumerate((False, True, True)):
            step = Visit(CELLS[1], tick), Visit(CELLS[2], tick + 1)
            self.assertEqual(is_safe(world, *step), is_open)

    def test_ghost_that_rushes_past_is_noticed(self) -> None:
        """It is far away before and after the tick."""
        left = place_actor(CELLS[1]).left
        world = create_world((Point(left, -900), Point(left, 900)))
        step = Visit(CELLS[1], 0), Visit(CELLS[2], 1)
        self.assertFalse(is_safe(world, *step))

    def test_every_ghost_counts(self) -> None:
        world = create_world(hide_from(0))
        both = world._replace(tracks=(hide_from(0), stand_at(3)))
        step = Visit(CELLS[1], 0), Visit(CELLS[2], 1)
        self.assertTrue(is_safe(world, *step))
        self.assertFalse(is_safe(both, *step))


class Escapes(TestCase):
    def test_two_free_cells_are_enough(self) -> None:
        self.assertTrue(has_exit_route(0, 8, ghost=3))

    def test_one_free_cell_is_a_trap(self) -> None:
        self.assertFalse(has_exit_route(0, 1, ghost=2))

    def test_no_moves_need_no_way(self) -> None:
        self.assertTrue(has_exit_route(0, 0, ghost=2))

    def test_highest_limit_works(self) -> None:
        """The way out goes back and forth between two cells."""
        world = create_world(stand_at(3)[:1] * (MOST_TICKS + 1))
        visits = frozenset({Visit(CELLS[0], 0)})
        self.assertTrue(has_escape(world, visits, MOST_TICKS))

    def test_all_moves_count(self) -> None:
        """The ghost arrives in the middle of the third move."""
        track = hide_from(2)[:3] + stand_at(2)
        world, visits = create_world(track), frozenset({Visit(CELLS[0], 0)})
        self.assertTrue(has_escape(world, visits, 2))
        self.assertFalse(has_escape(world, visits, 3))

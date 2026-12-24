"""Check courier movement, automatic events and state numbers."""
from itertools import product
from unittest import TestCase

from directions import EIGHT
from journey import Layout, PathState
from settings import ConfigurationError
from transport import encode, has_item, is_delivered, move, reset

SIZE, GOAL = 5, 24
CELLS = range(SIZE ** 2)
UP, LEFT, RIGHT = (EIGHT.index(step) for step in ((-1, 0), (0, -1), (0, 1)))
DOWN_RIGHT = EIGHT.index((1, 1))


def travel(layout: Layout, actions: tuple[int, ...]) -> PathState:
    path = reset(layout)
    for action in actions:
        path = move(layout, path, action)
    return path


class Movement(TestCase):
    def test_wall_keeps_position_and_costs_one(self) -> None:
        path = travel(Layout(SIZE, GOAL, 12, 0), (UP,))
        self.assertEqual(path, PathState((0, 0), None, -1))

    def test_pickup_is_automatic_and_paid_once(self) -> None:
        path = travel(Layout(SIZE, GOAL, 1, 0), (RIGHT, LEFT, RIGHT))
        self.assertEqual(path, PathState((0, 1, 0, 1), 1, 2))

    def test_goal_without_item_is_not_delivery(self) -> None:
        layout = Layout(SIZE, GOAL, 0, 23)
        path = travel(layout, (RIGHT,))
        self.assertFalse(is_delivered(layout, path))
        self.assertEqual(path.reward, -1)

    def test_delivery_is_automatic(self) -> None:
        layout = Layout(SIZE, GOAL, 12, 6)
        path = travel(layout, (DOWN_RIGHT,) * 3)
        self.assertTrue(is_delivered(layout, path))
        self.assertEqual(path, PathState((6, 12, 18, 24), 1, 22))

    def test_finished_path_never_changes(self) -> None:
        layout = Layout(SIZE, GOAL, 23, 23)
        path = travel(layout, (RIGHT,))
        self.assertEqual(path, PathState((23, 24), 0, 19))
        self.assertEqual(move(layout, path, LEFT), path)

    def test_custom_board_and_goal(self) -> None:
        layout = Layout(3, 1, 0, 0)
        self.assertTrue(is_delivered(layout, travel(layout, (RIGHT,))))


class Overlap(TestCase):
    def test_start_on_item_collects_without_bonus(self) -> None:
        path = reset(Layout(SIZE, GOAL, 7, 7))
        self.assertEqual(path, PathState((7,), 0, 0))

    def test_start_on_goal_still_needs_item(self) -> None:
        layout = Layout(SIZE, GOAL, 23, GOAL)
        self.assertFalse(is_delivered(layout, reset(layout)))
        path = travel(layout, (LEFT, RIGHT))
        self.assertEqual(path, PathState((24, 23, 24), 1, 23))

    def test_item_on_goal_earns_both_bonuses(self) -> None:
        layout = Layout(SIZE, GOAL, GOAL, 23)
        path = travel(layout, (RIGHT,))
        self.assertTrue(is_delivered(layout, path))
        self.assertEqual(path, PathState((23, 24), 1, 24))

    def test_only_full_overlap_starts_delivered(self) -> None:
        layouts = tuple(Layout(SIZE, GOAL, *p) for p in product(CELLS, CELLS))
        done = tuple(x for x in layouts if is_delivered(x, reset(x)))
        self.assertEqual(done, (Layout(SIZE, GOAL, GOAL, GOAL),))


class State(TestCase):
    def test_empty_states_are_distinct(self) -> None:
        layouts = (Layout(SIZE, GOAL, *p) for p in product(CELLS, CELLS))
        states = {encode(x, PathState((x.start,), None, 0)) for x in layouts}
        self.assertEqual(states, set(range(625)))

    def test_carrying_state_ignores_item_origin(self) -> None:
        path = PathState((3, 13), 1, 0)
        self.assertTrue(has_item(path))
        states = {encode(Layout(SIZE, GOAL, x, 3), path) for x in CELLS}
        self.assertEqual(states, {638})

    def test_invalid_layouts_rejected(self) -> None:
        for board in ((1, 0, 0, 0), (3, 9, 0, 0), (3, 8, 9, 0), (3, 8, 0, -1)):
            with self.assertRaisesRegex(ConfigurationError, "layout"):
                reset(Layout(*board))

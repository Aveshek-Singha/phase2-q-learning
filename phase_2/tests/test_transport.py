"""Check courier movement, automatic events and state numbers."""
from unittest import TestCase

from directions import EIGHT
from journey import Layout, PathState
from settings import ConfigurationError
from tests.constants import (
    CASES, CELLS, DOWN_RIGHT, GOAL, GRID, LEFT, RIGHT, UP,
)
from tests.layouts import list_layouts, travel
from transport import encode, has_item, is_delivered, move, reset


class Movement(TestCase):
    def test_wall_keeps_position_and_costs_one(self) -> None:
        path = travel(Layout(GRID, 12, 0), (UP,))
        self.assertEqual(path, PathState((0, 0), None, -1))

    def test_pickup_is_automatic_and_paid_once(self) -> None:
        path = travel(Layout(GRID, 1, 0), (RIGHT, LEFT, RIGHT))
        self.assertEqual(path, PathState((0, 1, 0, 1), 1, 2))

    def test_goal_without_item_is_not_delivery(self) -> None:
        layout = Layout(GRID, 0, 23)
        path = travel(layout, (RIGHT,))
        self.assertFalse(is_delivered(layout, path))
        self.assertEqual(path.reward, -1)

    def test_delivery_is_automatic(self) -> None:
        layout = Layout(GRID, 12, 6)
        path = travel(layout, (DOWN_RIGHT,) * 3)
        self.assertTrue(is_delivered(layout, path))
        self.assertEqual(path, PathState((6, 12, 18, 24), 1, 22))

    def test_finished_path_never_changes(self) -> None:
        layout = Layout(GRID, 23, 23)
        path = travel(layout, (RIGHT,))
        self.assertEqual(path, PathState((23, 24), 0, 19))
        self.assertEqual(move(layout, path, LEFT), path)

    def test_board_sets_size_goal_and_rewards(self) -> None:
        board = GRID._replace(size=3, goal=1, move=-7, pickup=1, delivery=2)
        path = travel(Layout(board, 0, 2), (LEFT, LEFT, RIGHT, RIGHT))
        self.assertEqual(path, PathState((2, 1, 0, 1), 2, -18))


class Overlap(TestCase):
    def test_start_on_item_collects_without_bonus(self) -> None:
        path = reset(Layout(GRID, 7, 7))
        self.assertEqual(path, PathState((7,), 0, 0))

    def test_start_on_goal_still_needs_item(self) -> None:
        layout = Layout(GRID, 23, GOAL)
        self.assertFalse(is_delivered(layout, reset(layout)))
        path = travel(layout, (LEFT, RIGHT))
        self.assertEqual(path, PathState((24, 23, 24), 1, 23))

    def test_item_on_goal_earns_both_bonuses(self) -> None:
        layout = Layout(GRID, GOAL, 23)
        path = travel(layout, (RIGHT,))
        self.assertTrue(is_delivered(layout, path))
        self.assertEqual(path, PathState((23, 24), 1, 24))

    def test_only_full_overlap_starts_delivered(self) -> None:
        finished = tuple(
            layout for layout in list_layouts()
            if is_delivered(layout, reset(layout))
        )
        self.assertEqual(finished, (Layout(GRID, GOAL, GOAL),))


class State(TestCase):
    def test_empty_states_are_distinct(self) -> None:
        states = {
            encode(layout, PathState((layout.start,), None, 0))
            for layout in list_layouts()
        }
        self.assertEqual(states, set(range(CASES)))

    def test_carrying_state_ignores_item_origin(self) -> None:
        path = PathState((3, 13), 1, 0)
        self.assertTrue(has_item(path))
        states = {encode(Layout(GRID, item, 3), path) for item in range(CELLS)}
        self.assertEqual(states, {CASES + 13})

    def test_invalid_layouts_rejected(self) -> None:
        tiny, outside = GRID._replace(size=1), GRID._replace(goal=CELLS)
        places = ((tiny, 0, 0), (outside, 0, 0),
                  (GRID, CELLS, 0), (GRID, 0, -1))
        for place in places:
            with self.assertRaisesRegex(ConfigurationError, "layout"):
                reset(Layout(*place))

    def test_unknown_actions_rejected(self) -> None:
        layout = Layout(GRID, 12, 0)
        for action in (-1, len(EIGHT)):
            with self.assertRaisesRegex(ConfigurationError, "action"):
                move(layout, reset(layout), action)

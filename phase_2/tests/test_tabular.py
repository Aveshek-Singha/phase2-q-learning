from unittest import TestCase

from tabular import (
    calculate_epsilon, choose, freeze, greedy, replace, update,
)
from values import Rates, Table, Target


class Bellman(TestCase):
    def test_numeric_target(self) -> None:
        self.assertAlmostEqual(
            update(2.0, Target(-1, 4.0), Rates(0.95, 0.25)), 2.2
        )

    def test_exploration(self) -> None:
        self.assertEqual(choose((2.0, 0.0), (0.09, 0.5), 0.1), 1)
        self.assertEqual(calculate_epsilon(13, 10.0, 0.05), 0.05)

    def test_tie(self) -> None:
        self.assertEqual(choose((3.0, 3.0), (0.8, 0.7), 0.0), 1)
        self.assertEqual(greedy((3.0, 3.0)), 0)

    def test_terminal_reward(self) -> None:
        target = Target(19, 0.0)
        self.assertEqual(update(15.0, target, Rates(0.95, 0.25)), 16.0)

    def test_learning_rate_limits(self) -> None:
        target = Target(-1, 4.0)
        self.assertEqual(update(2.0, target, Rates(0.5, 0.0)), 2.0)
        self.assertEqual(update(2.0, target, Rates(0.5, 1.0)), 1.0)

    def test_replacement_preserves_original_row(self) -> None:
        row = (1.0, 2.0, 3.0)
        changed = replace(row, 1, -4.0)
        self.assertEqual(changed, (1.0, -4.0, 3.0))
        self.assertEqual(row, (1.0, 2.0, 3.0))

    def test_frozen_actions_follow_state_order(self) -> None:
        table: Table = {1: (3.0, 3.0), 0: (-2.0, -1.0)}
        self.assertEqual(freeze(table), (1, 0))

    def test_decay_stops_at_floor(self) -> None:
        self.assertEqual(calculate_epsilon(0, 10.0, 0.05), 1.0)
        self.assertAlmostEqual(calculate_epsilon(5, 10.0, 0.05), 0.525)
        self.assertEqual(calculate_epsilon(10, 10.0, 0.05), 0.05)

    def test_exploration_boundary_uses_best_action(self) -> None:
        row = (-4.0, -1.0, -3.0)
        self.assertEqual(choose(row, (0.25, 0.0), 0.25), 1)

    def test_exploration_reaches_each_rover_action(self) -> None:
        row = (0.0,) * 5
        draws = (0.05, 0.15, 0.25, 0.35, 0.45)
        actions = tuple(choose(row, (draw, 0.0), 0.5) for draw in draws)
        self.assertEqual(actions, (0, 1, 2, 3, 4))

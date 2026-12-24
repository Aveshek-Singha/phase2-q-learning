"""Check single learning steps against values worked out by hand."""
from random import Random
from unittest import TestCase

from directions import EIGHT
from driver import attempt, get_target, learn, pick_action, step
from journey import Layout, Lesson, PathState, Student
from tabular import replace
from tests.constants import GOAL, GRID, RIGHT, TRAINING_CAP, UP
from train_transport import create_table
from transport import encode, is_delivered, reset
from values import Table

LAYOUT = Layout(GRID, 12, 0)
STATE = encode(LAYOUT, reset(LAYOUT))
ZEROS = (0.0,) * len(EIGHT)
SEED = 1


def create_lesson(layout: Layout) -> Lesson:
    return Lesson(layout, Random(SEED), 0.0)


def fill_table(action: int, value: float) -> Table:
    row = replace(ZEROS, action, value)
    return dict.fromkeys(create_table(GRID), row)


class Update(TestCase):
    def test_ordinary_move_uses_best_next_value(self) -> None:
        table = fill_table(RIGHT, 2.0) | {STATE + 1: replace(ZEROS, UP, 4.0)}
        student = Student(table, reset(LAYOUT))
        moved = learn(create_lesson(LAYOUT), student, RIGHT)
        self.assertEqual(moved.path.cells, (0, 1))
        self.assertAlmostEqual(moved.table[STATE][RIGHT], 2.2)

    def test_update_changes_one_value_only(self) -> None:
        student = Student(create_table(GRID), reset(LAYOUT))
        moved = learn(create_lesson(LAYOUT), student, RIGHT)
        expected = {STATE: replace(ZEROS, RIGHT, -0.25)}
        self.assertEqual(moved.table, student.table | expected)
        self.assertEqual(student.table, create_table(GRID))

    def test_delivery_ignores_next_value(self) -> None:
        layout = Layout(GRID, 23, 23)
        before = Student(fill_table(UP, 100.0), reset(layout))
        target = get_target(layout, before, PathState((23, GOAL), 0, 19))
        self.assertEqual(target, (19, 0.0))

    def test_wall_uses_the_same_state_as_next(self) -> None:
        student = Student(fill_table(UP, 8.0), reset(LAYOUT))
        moved = learn(create_lesson(LAYOUT), student, UP)
        self.assertEqual(moved.path.cells, (0, 0))
        self.assertAlmostEqual(moved.table[STATE][UP], 7.65)


class Attempt(TestCase):
    def test_finished_attempt_learns_nothing(self) -> None:
        layout = Layout(GRID, GOAL, GOAL)
        student = Student(create_table(GRID), reset(layout))
        self.assertIs(step(create_lesson(layout), student, 0), student)

    def test_step_follows_best_value_without_exploration(self) -> None:
        student = Student(fill_table(RIGHT, 1.0), reset(LAYOUT))
        moved = step(create_lesson(LAYOUT), student, 0)
        self.assertEqual(moved.path.cells, (0, 1))

    def test_ties_use_the_second_random_draw(self) -> None:
        rng = Random(SEED)
        choices = tuple(int(rng.random() * len(EIGHT)) for _ in range(2))
        student = Student(create_table(GRID), reset(LAYOUT))
        action = pick_action(create_lesson(LAYOUT), student)
        self.assertEqual((choices, action), ((1, 6), 6))

    def test_attempt_stops_at_training_cap(self) -> None:
        table = fill_table(UP, 1000.0)
        student = attempt(create_lesson(LAYOUT), table)
        self.assertEqual(student.path.cells, (0,) * (TRAINING_CAP + 1))
        self.assertFalse(is_delivered(LAYOUT, student.path))

    def test_unfinished_path_keeps_its_future_value(self) -> None:
        cells = (0,) * TRAINING_CAP
        student = Student(fill_table(UP, 8.0), PathState(cells, None, -49))
        moved = PathState(cells + (0,), None, -50)
        self.assertEqual(get_target(LAYOUT, student, moved), (-1, 8.0))

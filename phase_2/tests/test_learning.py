"""Check rover Q updates against values worked out by hand."""
from unittest import TestCase

from fleet import Kind, Rover, Turn, World
from learning import forecast_flood, learn_turn
from tests.constants import DOWN, EMPTY, LEFT, LOADED, RIGHT, UP
from tests.lessons import (
    EXPECTED, LAKE, SAMPLED, ZEROS, fill_futures, find_dry, find_flooded,
    learn_moves, make_move, observe,
)
from train_rovers import create_table
from training import Experience

WEST = Rover(Kind.TYPE_A, 10, EMPTY)
STEP = make_move(WEST, RIGHT)
FUTURES = fill_futures(STEP.end, dry=10.0, flooded=20.0)


class Future(TestCase):
    def test_flood_forecast_uses_the_flip_chance(self) -> None:
        self.assertEqual(forecast_flood(LAKE, is_flooded=False), 0.25)
        self.assertEqual(forecast_flood(LAKE, is_flooded=True), 0.75)

    def test_expected_update_weighs_both_lake_states(self) -> None:
        for has_flipped in (False, True):
            step = observe((STEP,), has_flipped=has_flipped)
            row = find_dry(learn_turn(EXPECTED, FUTURES, step), WEST)
            # 0.2 * (-5 + 0.5 * (0.75 * 10 + 0.25 * 20))
            self.assertAlmostEqual(row[RIGHT], 0.25)

    def test_sampled_update_uses_the_lake_that_followed(self) -> None:
        for has_flipped, value in ((False, 0.0), (True, 1.0)):
            step = observe((STEP,), has_flipped=has_flipped)
            row = find_dry(learn_turn(SAMPLED, FUTURES, step), WEST)
            self.assertAlmostEqual(row[RIGHT], value)

    def test_delivery_has_no_future(self) -> None:
        rover = Rover(Kind.TYPE_A, 11, LOADED)
        move = make_move(rover, LEFT)
        table = fill_futures(move.end, dry=100.0, flooded=100.0)
        for rule in (EXPECTED, SAMPLED):
            row = find_dry(learn_moves(rule, table, (move,)), rover)
            self.assertAlmostEqual(row[LEFT], 9.0)


class Sharing(TestCase):
    def test_flooded_step_changes_the_flooded_row(self) -> None:
        events = observe((STEP,), has_flipped=False).turn.events
        dry = World(is_flooded=False, slots=())
        step = Experience(is_flooded=True, turn=Turn(events, dry))
        table = learn_turn(SAMPLED, create_table(LAKE), step)
        self.assertEqual(find_dry(table, WEST), ZEROS)
        self.assertAlmostEqual(find_flooded(table, WEST)[RIGHT], -1.0)

    def test_equal_moves_make_one_update(self) -> None:
        once = learn_moves(EXPECTED, FUTURES, (STEP,))
        self.assertEqual(learn_moves(EXPECTED, FUTURES, (STEP,) * 3), once)

    def test_different_actions_in_one_state_both_count(self) -> None:
        moves = tuple(make_move(WEST, action) for action in (UP, DOWN))
        table = learn_moves(EXPECTED, create_table(LAKE), moves)
        row = find_dry(table, WEST)
        self.assertEqual(row, (-1.0, -1.0, 0.0, 0.0, 0.0))

    def test_moves_use_the_table_from_before_the_step(self) -> None:
        first = make_move(STEP.end, DOWN)
        alone = learn_moves(EXPECTED, FUTURES, (STEP,))
        both = learn_moves(EXPECTED, FUTURES, (first, STEP))
        rows = tuple(find_dry(table, WEST) for table in (alone, both))
        self.assertEqual(rows[0], rows[1])

    def test_both_types_learn_from_their_shared_collision(self) -> None:
        west = Rover(Kind.TYPE_A, 11, EMPTY)
        north = Rover(Kind.TYPE_B, 7, EMPTY)
        moves = (make_move(west, RIGHT), make_move(north, DOWN))
        table = learn_moves(EXPECTED, create_table(LAKE), moves)
        self.assertAlmostEqual(find_dry(table, west)[RIGHT], -5.0)
        self.assertAlmostEqual(find_dry(table, north)[DOWN], -5.0)

    def test_old_table_stays_unchanged(self) -> None:
        table = create_table(LAKE)
        learn_moves(EXPECTED, table, (STEP,))
        self.assertEqual(table, create_table(LAKE))

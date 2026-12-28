"""Check the joint verdict, including after one courier returns."""
from random import Random
from unittest import TestCase

from exam import LEGS, SEEDS, Case
from rules import COURIERS, MAX_MOVES
from shuttle import Place
from team_models import ALL_STARTS, Return, Team
from team_scores import evaluate_team, format_table, has_passed, summarize
from team_trials import run_team, take_action
from tests.detours import LOOP, SAME_ROW, STUCK
from tests.routes import create_policy, list_known_cases
from tests.scenes import LAYOUT
from tests.team_cases import (
    DONE, FIRST, MIXED, ORDER_SEED, STARTS_PER_LAYOUT, TEAM_ROWS, WORLD,
)


class JointTests(TestCase):
    def test_loop_returns_everyone(self) -> None:
        team = run_team(create_policy(LOOP), Random(ORDER_SEED), MIXED)
        self.assertEqual(team.trips, (DONE,) * COURIERS)
        self.assertTrue(has_passed(team))

    def test_head_on_collision_fails_team(self) -> None:
        team = run_team(create_policy(SAME_ROW), Random(ORDER_SEED), MIXED)
        self.assertTrue(team.has_collided)
        self.assertFalse(has_passed(team))

    def test_stuck_couriers_use_all_turns(self) -> None:
        case = Case(LAYOUT, (Place.DROPOFF,) * COURIERS)
        team = run_team(create_policy(STUCK), Random(ORDER_SEED), case)
        self.assertEqual(team.trips, (Return(MAX_MOVES),) * COURIERS)
        self.assertFalse(has_passed(team))

    def test_first_return_does_not_stop_movement(self) -> None:
        team = Team(WORLD, (DONE, Return(), DONE, DONE))
        moved = take_action(team, create_policy(LOOP), 0)
        self.assertNotEqual(moved.world, WORLD)
        self.assertEqual(moved.trips[0], DONE)
        self.assertFalse(has_passed(moved))

    def test_last_courier_controls_threshold(self) -> None:
        exact = Team(WORLD, (*FIRST, Return(MAX_MOVES, LEGS)))
        late = Team(WORLD, (*FIRST, Return(MAX_MOVES, LEGS - 1)))
        cases = exact, late, exact._replace(has_collided=True)
        row = summarize(ORDER_SEED, ALL_STARTS, cases)
        totals = row.passed, row.quick, row.collided, row.late
        self.assertEqual(totals, (1, 0, 1, 1))

    def test_uniform_rows_are_subsets(self) -> None:
        rows = evaluate_team(create_policy(LOOP), list_known_cases())
        expected = [STARTS_PER_LAYOUT, 1, 1] * len(SEEDS)
        self.assertEqual([row.cases for row in rows], expected)
        self.assertTrue(all(row.quick == row.cases for row in rows))
        self.assertEqual(len(format_table(rows).splitlines()), TEAM_ROWS + 1)

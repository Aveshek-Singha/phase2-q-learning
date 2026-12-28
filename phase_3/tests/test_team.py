"""Check the joint verdict, including after one courier returns."""
from random import Random
from unittest import TestCase

from exam import Case
from shuttle import Place
from starts import create_world
from team_scores import evaluate_team, format_table, passed, summarize
from team_trials import Return, Team, run_team, take_action
from tests.detours import LOOP, SAME_ROW, STUCK
from tests.routes import create_policy, list_known_cases
from tests.scenes import LAYOUT

STARTS = (Place.DROPOFF, Place.PICKUP) * 2
MIXED = Case(LAYOUT, STARTS)
WORLD = create_world(*MIXED)
DONE = Return(10, 2)


class JointTests(TestCase):
    def test_loop_returns_everyone(self) -> None:
        team = run_team(create_policy(LOOP), Random(17), MIXED)
        self.assertEqual(team.trips, (DONE,) * 4)
        self.assertTrue(passed(team))

    def test_head_on_collision_fails_team(self) -> None:
        team = run_team(create_policy(SAME_ROW), Random(17), MIXED)
        self.assertTrue(team.collided)
        self.assertFalse(passed(team))

    def test_stuck_couriers_use_all_turns(self) -> None:
        case = Case(LAYOUT, (Place.DROPOFF,) * 4)
        team = run_team(create_policy(STUCK), Random(17), case)
        self.assertEqual(team.trips, (Return(25, 0),) * 4)
        self.assertFalse(passed(team))

    def test_first_return_does_not_stop_movement(self) -> None:
        team = Team(WORLD, (DONE, Return(), DONE, DONE))
        moved = take_action(team, create_policy(LOOP), 0)
        self.assertNotEqual(moved.world, WORLD)
        self.assertEqual(moved.trips[0], DONE)
        self.assertFalse(passed(moved))

    def test_last_courier_controls_threshold(self) -> None:
        exact = Team(WORLD, (DONE,) * 3 + (Return(25, 2),))
        late = Team(WORLD, (DONE,) * 3 + (Return(25, 1),))
        hit = exact._replace(collided=True)
        row = summarize(501, "all", (exact, late, hit))
        self.assertEqual((row.passed, row.quick), (1, 0))
        self.assertEqual((row.collided, row.late), (1, 1))

    def test_uniform_rows_are_subsets(self) -> None:
        rows = evaluate_team(create_policy(LOOP), list_known_cases())
        self.assertEqual([row.cases for row in rows], [16, 1, 1] * 3)
        self.assertTrue(all(row.quick == row.cases for row in rows))
        self.assertEqual(len(format_table(rows).splitlines()), 10)

"""Check how the rovers explore, act and learn in one step."""
from random import Random
from unittest import TestCase

from coach import create_coach, pick_action, run_step, run_window
from directions import MOVES, WAIT
from fleet import Stream
from mission import create_mission, create_stream
from tabular import replace
from tests.constants import DOWN, FLEET, LEFT
from tests.lessons import ZEROS, fill_futures, find_dry, find_flooded
from tests.worlds import DRY_WEST, WEST_SHORE
from train_rovers import create_table
from training import Counts, Learner, Method

WEST = WEST_SHORE.rover
FUTURES = fill_futures(WEST, dry=10.0, flooded=20.0)
GUIDED = Learner(FUTURES, DRY_WEST, Counts())
GREEDY = create_coach(FLEET, Method.EXPECTED)._replace(chance=0.0)
WAITING = replace(ZEROS, WAIT, 1000.0)
# Exploration ends after the first of two windows.
LAKE = FLEET._replace(window=20, windows=2, decay=0.5, floor=0.0)


class Choice(TestCase):
    def test_coach_starts_exploring_with_the_given_settings(self) -> None:
        lake = FLEET._replace(flip=0.9)
        coach = create_coach(lake, Method.EXPECTED)
        self.assertEqual(coach.mission.lake, lake)
        self.assertEqual(coach.chance, 1.0)

    def test_action_depends_on_the_lake_the_rover_sees(self) -> None:
        for is_flooded, action in ((False, DOWN), (True, LEFT)):
            world = DRY_WEST._replace(is_flooded=is_flooded)
            learner = GUIDED._replace(world=world)
            self.assertEqual(pick_action(GREEDY, learner, WEST_SHORE), action)

    def test_ties_use_the_second_random_draw(self) -> None:
        rng = Random(1)
        choices = tuple(int(rng.random() * len(MOVES)) for _ in range(2))
        coach = GREEDY._replace(explore=Random(1))
        learner = GUIDED._replace(table=create_table(FLEET))
        action = pick_action(coach, learner, WEST_SHORE)
        self.assertEqual((choices, action), ((0, 4), 4))

    def test_exploration_has_its_own_stream(self) -> None:
        coach = create_coach(FLEET, Method.EXPECTED)
        draw = create_stream(FLEET.seed, Stream.EXPLORE).random()
        self.assertEqual(coach.explore.random(), draw)
        pick_action(coach, GUIDED, WEST_SHORE)
        water = create_mission(FLEET).water.random()
        self.assertEqual(coach.mission.water.random(), water)


class Step(TestCase):
    def test_update_belongs_to_the_lake_before_the_flip(self) -> None:
        coach = create_coach(FLEET._replace(flip=1.0), Method.EXPECTED)
        after = run_step(coach._replace(chance=0.0), GUIDED, 0)
        self.assertTrue(after.world.is_flooded)
        rows = (GUIDED.table, after.table)
        self.assertLess(find_dry(rows[1], WEST), find_dry(rows[0], WEST))
        self.assertEqual(*(find_flooded(table, WEST) for table in rows))

    def test_window_sets_its_own_exploration(self) -> None:
        table = dict.fromkeys(create_table(LAKE), WAITING)
        learner = GUIDED._replace(table=table)
        coach = create_coach(LAKE, Method.EXPECTED)
        first, last = (run_window(coach, learner, index) for index in (0, 1))
        self.assertEqual(last.counts.reward, LAKE.wait * LAKE.window)
        self.assertLess(first.counts.reward, last.counts.reward)

"""Train from an empty table and test the frozen policy."""
from functools import lru_cache
from random import Random
from unittest import TestCase

from configuration import BOARD
from directions import EIGHT
from journey import Progress, Session, Trip
from settings import LIMIT, MAX_EPISODES
from tabular import freeze
from tests.constants import CASES, GOAL, GRID, SIZE, STATES
from train_transport import create_table, draw_lesson, learn_transport
from transport import has_item, is_delivered
from transport_eval import count_steps, evaluate, has_passed

SMALL = GRID._replace(size=3, goal=4, episodes=60, checkpoint=25)
HARD = SMALL._replace(size=SIZE, goal=GOAL)


@lru_cache(maxsize=1)
def train_once() -> Progress:
    return learn_transport()


def replay_reward(trip: Trip) -> int:
    """Add up the pinned rewards from the events along the path."""
    steps = count_steps(trip)
    has_moved_to_item = all((has_item(trip.path), trip.path.pickup))
    has_moved_to_goal = all((is_delivered(*trip), steps))
    return 5 * has_moved_to_item + 20 * has_moved_to_goal - steps


class Preparation(TestCase):
    def test_table_starts_at_zero_for_every_state(self) -> None:
        table = create_table(GRID)
        self.assertEqual(tuple(table), tuple(range(STATES)))
        self.assertEqual(set(table.values()), {(0.0,) * len(EIGHT)})

    def test_lessons_cover_all_starts_and_items(self) -> None:
        session = Session(SMALL, Random(SMALL.seed))
        layouts = {draw_lesson(session, index).layout for index in range(1000)}
        self.assertEqual(len(layouts), SMALL.size ** 4)

    def test_exploration_starts_full_and_reaches_floor(self) -> None:
        session = Session(BOARD, Random(BOARD.seed))
        self.assertEqual(draw_lesson(session, 0).chance, 1.0)
        final = draw_lesson(session, BOARD.decay)
        self.assertEqual(final.chance, BOARD.floor)


class Schedule(TestCase):
    def test_unsolved_training_stops_at_episode_limit(self) -> None:
        run = learn_transport(HARD)
        episodes = tuple(check.episode for check in run.checks)
        self.assertEqual(episodes, (0, 25, 50, 60))
        self.assertEqual(len(run.trips), HARD.episodes)

    def test_same_seed_repeats_the_same_run(self) -> None:
        self.assertEqual(learn_transport(SMALL), learn_transport(SMALL))

    def test_board_seed_changes_the_run(self) -> None:
        boards = (SMALL, SMALL._replace(seed=SMALL.seed + 1))
        runs = (learn_transport(board).trips for board in boards)
        paths = {tuple(trip.path for trip in trips) for trips in runs}
        self.assertEqual(len(paths), len(boards))

    def test_every_episode_logs_its_reward(self) -> None:
        trips = learn_transport(SMALL).trips
        logged = tuple(trip.path.reward for trip in trips)
        self.assertEqual(logged, tuple(map(replay_reward, trips)))

    def test_other_board_size_can_be_solved(self) -> None:
        run = learn_transport(SMALL._replace(episodes=5000, checkpoint=250))
        self.assertTrue(has_passed(run.checks[-1]))


class Target(TestCase):
    def test_frozen_policy_delivers_every_case_in_time(self) -> None:
        trips = evaluate(freeze(train_once().table), BOARD)
        self.assertEqual(len(trips), CASES)
        self.assertTrue(all(is_delivered(*trip) for trip in trips))
        self.assertLessEqual(max(map(count_steps, trips)), LIMIT)

    def test_training_stops_at_first_passing_check(self) -> None:
        run = train_once()
        passed = tuple(has_passed(check) for check in run.checks)
        self.assertEqual(passed.index(True), len(passed) - 1)
        self.assertEqual(run.checks[-1].episode, len(run.trips))
        self.assertLess(len(run.trips), MAX_EPISODES)

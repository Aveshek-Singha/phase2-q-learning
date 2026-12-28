"""Check the pictures of a short game in a corridor."""
from unittest import TestCase

from frames import create_frames
from game import play
from scene_style import FRAMES_PER_TICK, LAST_FRAMES
from shapes import Point
from tests.corridors import CELLS, create_game

# The ghost walks far below the corridor, 30 pixels in each tick.
TRACK = tuple(Point(30 * tick, 900) for tick in range(20))
# Pac-Man walks from column 2 to the food in column 0.
GAME = create_game(TRACK, 2, 0)
FRAMES = tuple(create_frames(GAME, tuple(play(GAME))))
MOVES = 2


class Pictures(TestCase):
    def test_number_of_pictures(self) -> None:
        expected = MOVES * FRAMES_PER_TICK + LAST_FRAMES
        self.assertEqual(len(FRAMES), expected)

    def test_actors_move_evenly_between_two_ticks(self) -> None:
        """The center is 16 pixels away from the corner."""
        pac_man, ghost = zip(*(frame.actors for frame in FRAMES[:5]))
        lefts = 93, 78, 63, 48, 33
        self.assertEqual(pac_man, tuple((left, 35) for left in lefts))
        lefts_below = 16, 31, 46, 61, 76
        self.assertEqual(ghost, tuple((left, 916) for left in lefts_below))

    def test_plan_changes_with_the_tick(self) -> None:
        first, second, third, *_ = (frame.plan for frame in FRAMES)
        self.assertEqual(first, second)
        self.assertEqual(first.way, (CELLS[2], CELLS[1], CELLS[0]))
        self.assertEqual(third.way, (CELLS[1], CELLS[0]))

    def test_food_stays_until_pac_man_arrives(self) -> None:
        before, after = FRAMES[3].plan, FRAMES[4].plan
        self.assertEqual(before.food, {CELLS[0]})
        self.assertEqual(before.caption, "Move 1: 0 of 1 dots eaten")
        self.assertEqual(after.food, frozenset())
        self.assertEqual(after.caption, "Move 2: 1 of 1 dots eaten")

    def test_last_picture_stays(self) -> None:
        self.assertEqual(FRAMES[4].plan.way, ())
        self.assertEqual(set(FRAMES[4:]), {FRAMES[4]})

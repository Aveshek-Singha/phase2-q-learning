"""Play the real maze once and check every move in another way."""
from itertools import pairwise, starmap
from unittest import TestCase

from bounds import GAME_TICKS
from config_file import load_limits
from game import create_game, is_running, play
from geometry import place_actor
from ghosts import Track
from motion import Motion
from rules import ACTOR, CONFIG_FILE, STEP
from shapes import Point
from tests.scenes import BLUEPRINT, MAZE
from world import Visit

GAME = create_game(BLUEPRINT, load_limits(CONFIG_FILE))
TURNS = tuple(play(GAME))


def find_place(move: Motion, pixel: int) -> Point:
    """The place after this pixel, multiplied by STEP."""
    rest = STEP - pixel
    return Point(
        rest * move.start.left + pixel * move.end.left,
        rest * move.start.top + pixel * move.end.top,
    )


def measure_distance(first: Motion, second: Motion, pixel: int) -> int:
    """The larger distance on both axes. Below ACTOR they overlap."""
    one, two = find_place(first, pixel), find_place(second, pixel)
    return max(abs(one.left - two.left), abs(one.top - two.top))


def find_nearest(first: Motion, second: Motion) -> int:
    pixels = range(STEP + 1)
    return min(measure_distance(first, second, pixel) for pixel in pixels)


def list_motions(places: Track) -> tuple[Motion, ...]:
    return tuple(starmap(Motion, pairwise(places)))


class RealMaze(TestCase):
    def test_all_food_is_gone_at_the_end(self) -> None:
        self.assertEqual(TURNS[0].food, MAZE.food)
        self.assertEqual(TURNS[-1].food, frozenset())
        self.assertEqual(TURNS[-1].visit.tick, 324)

    def test_longest_game(self) -> None:
        """No step may follow at tick GAME_TICKS."""
        for tick, expected in ((GAME_TICKS - 1, True), (GAME_TICKS, False)):
            turn = TURNS[0]._replace(visit=Visit(MAZE.start, tick))
            self.assertIs(is_running(GAME, turn), expected)

    def test_only_visited_food_disappears(self) -> None:
        for before, after in pairwise(TURNS):
            eaten = before.food - after.food
            self.assertEqual(eaten, before.food & {after.visit.cell})

    def test_every_move_goes_to_an_open_neighbor(self) -> None:
        for before, after in pairwise(TURNS):
            self.assertEqual(after.visit.tick, before.visit.tick + 1)
            exits = MAZE.exits[before.visit.cell]
            self.assertIn(after.visit.cell, exits)

    def test_no_ghost_overlaps_at_any_pixel(self) -> None:
        places = (place_actor(turn.visit.cell) for turn in TURNS)
        steps = list_motions(tuple(places))
        for track in GAME.world.tracks:
            ghost = list_motions(track[:len(TURNS)])
            nearest = min(map(find_nearest, steps, ghost))
            self.assertGreaterEqual(nearest, ACTOR * STEP)

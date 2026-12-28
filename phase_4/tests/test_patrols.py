"""Check the ghosts against steps worked out by hand."""
from unittest import TestCase

from ghosts import Cursor, Ghost, Leg, Route
from patrols import (
    advance_cursor, find_leg, move_ghost, trace_ghost, trace_ghosts,
)
from shapes import Box, Point
from tests.scenes import (
    BLINKY, BLUEPRINT, CLYDE, CORNER, INKY, PINKY, WALL,
)


def list_cursors(count: int) -> tuple[Cursor, ...]:
    """Follow the counter of the small ghost for some ticks."""
    if count == 0:
        return (Cursor(0, 0),)
    earlier = list_cursors(count - 1)
    return *earlier, advance_cursor(CORNER, earlier[-1])


class Counters(TestCase):
    def test_a_leg_counts_up_to_its_repeats(self) -> None:
        lap = (0, 0), (0, 1), (0, 2), (1, 0), (1, 1)
        self.assertEqual(list_cursors(6), (*lap, (0, 0), (0, 1)))

    def test_restart_leg_follows_the_last_leg(self) -> None:
        last = len(CLYDE.legs) - 1
        end = Cursor(last, CLYDE.legs[last].repeats)
        self.assertEqual(advance_cursor(CLYDE, end), (2, 0))

    def test_speed_is_read_one_place_ahead(self) -> None:
        right, down = CORNER.legs
        self.assertEqual(find_leg(CORNER, Cursor(0, 1)), right)
        self.assertEqual(find_leg(CORNER, Cursor(0, 2)), down)
        self.assertEqual(find_leg(CORNER, Cursor(1, 1)), right)


class Steps(TestCase):
    def test_wall_stops_the_step(self) -> None:
        start = Point(0, 0)
        self.assertEqual(move_ghost(start, Leg(10, 0, 1), (WALL,)), (10, 0))
        self.assertEqual(move_ghost(start, Leg(11, 0, 1), (WALL,)), start)

    def test_small_route(self) -> None:
        track = trace_ghost(Route(CORNER, ()), 6)
        places = (0, 0), (5, 0), (5, 7), (5, 14), (10, 14), (15, 14)
        self.assertEqual(track, (*places, (20, 14)))

    def test_counter_goes_on_at_a_wall(self) -> None:
        track = trace_ghost(Route(CORNER, (Box(36, 0, 6, 9),)), 4)
        self.assertEqual(track, ((0, 0), (0, 0), (0, 7), (0, 14), (5, 14)))


class SavedGhosts(TestCase):
    def assert_track(self, ghost: Ghost, *places: tuple[int, int]) -> None:
        track = trace_ghost(Route(ghost, BLUEPRINT.walls), len(places))
        self.assertEqual(track, (ghost.start, *places))

    # A short wall lies just above this place. It stops both ghosts
    # until their routes turn east.
    def test_first_ticks_at_the_wall(self) -> None:
        stop, turn = (287, 199), (302, 199)
        self.assert_track(PINKY, (287, 229), stop, stop, turn)
        self.assert_track(BLINKY, stop, stop, stop, turn)

    def test_first_ticks_through_the_gate(self) -> None:
        inky = (285, 259), (285, 244), (285, 229), (285, 214)
        clyde = (289, 259), (289, 244), (289, 229), (289, 214)
        self.assert_track(INKY, *inky)
        self.assert_track(CLYDE, *clyde)

    def test_later_places_equal_the_skeleton(self) -> None:
        """A run of the original program recorded these places."""
        tracks = trace_ghosts(BLUEPRINT, 400)
        places = (77, 454), (527, 259), (165, 199), (139, 259)
        self.assertEqual(tuple(track[400] for track in tracks), places)

    def test_whole_routes_equal_the_skeleton(self) -> None:
        """The sums of all places also come from the original run."""
        tracks = trace_ghosts(BLUEPRINT, 400)
        sums = tuple(tuple(map(sum, zip(*track))) for track in tracks)
        pinky, blinky = (127_762, 145_544), (179_467, 113_909)
        inky, clyde = (135_570, 62_489), (68_234, 146_159)
        self.assertEqual(sums, (pinky, blinky, inky, clyde))

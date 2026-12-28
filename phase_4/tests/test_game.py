"""Check the course of short games in a corridor."""
from unittest import TestCase

from game import is_running, play, start_turn
from tests.corridors import CELLS, LIMITS, create_game, hide_from, stand_at
from world import Game, Limits, Visit


def list_places(game: Game) -> tuple[int, ...]:
    """The column of Pac-Man at every tick."""
    return tuple(turn.visit.cell.column for turn in play(game))


class Course(TestCase):
    def test_all_food_is_eaten(self) -> None:
        """Column 1 is nearer, so Pac-Man turns around there."""
        turns = tuple(play(create_game(hide_from(0), 2, 1, 5)))
        columns = tuple(turn.visit.cell.column for turn in turns)
        left = tuple(len(turn.food) for turn in turns)
        self.assertEqual(columns, (2, 1, 2, 3, 4, 5))
        self.assertEqual(left, (2, 1, 1, 1, 1, 0))

    def test_every_turn_takes_one_tick(self) -> None:
        turns = play(create_game(hide_from(0), 0, 3))
        visits = tuple(turn.visit for turn in turns)
        expected = tuple(Visit(CELLS[tick], tick) for tick in range(4))
        self.assertEqual(visits, expected)


class End(TestCase):
    def test_no_food_ends_the_game(self) -> None:
        self.assertEqual(list_places(create_game(hide_from(0), 3)), (3,))

    def test_no_safe_way_ends_the_game(self) -> None:
        self.assertEqual(list_places(create_game(stand_at(3), 0, 5)), (0,))

    def test_known_places_of_the_ghosts_end_the_game(self) -> None:
        """The search after tick 1 looks at places up to tick 15."""
        track = hide_from(0)[:1] * (2 + sum(LIMITS))
        self.assertEqual(list_places(create_game(track, 0, 5)), (0, 1, 2))

    def test_shortest_track_that_is_long_enough(self) -> None:
        game = create_game(hide_from(0)[:1] * 8, 0, 5)
        for limits, expected in ((Limits(5, 2), True), (Limits(5, 3), False)):
            changed = game._replace(limits=limits)
            result = is_running(changed, start_turn(changed))
            self.assertIs(result, expected)

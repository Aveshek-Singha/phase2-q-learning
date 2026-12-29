"""Play the whole game: plan, take one step and plan again."""
from collections.abc import Iterator
from functools import partial
from itertools import accumulate, repeat

from bounds import GAME_TICKS
from food_search import FoodSearch
from layout import Blueprint
from maze import build_maze
from patrols import trace_ghosts
from search import find_path
from world import Game, Limits, Turn, Visit, World


def create_game(blueprint: Blueprint, limits: Limits) -> Game:
    """The last search starts one tick before the longest game ends."""
    ticks = GAME_TICKS - 1 + limits.count_ticks()
    world = World(build_maze(blueprint), trace_ghosts(blueprint, ticks))
    return Game(world, limits)


def start_turn(game: Game) -> Turn:
    maze = game.world.maze
    return Turn(Visit(maze.start, 0), maze.food)


def has_time(game: Game, turn: Turn) -> bool:
    """A search may not look further than the ghosts are known."""
    latest = turn.visit.tick + game.limits.count_ticks()
    return all(latest < len(track) for track in game.world.tracks)


def is_running(game: Game, turn: Turn) -> bool:
    has_food = len(turn.food) > 0
    return all((has_food, has_time(game, turn)))


def find_way(game: Game, turn: Turn) -> tuple[Visit, ...]:
    """The visits up to the next food, or none if the game ends."""
    if is_running(game, turn):
        world, limits = game
        problem = FoodSearch(world, turn.visit, turn.food, limits)
        return find_path(problem).path
    return ()


def take_step(turn: Turn, visit: Visit) -> Turn:
    """Pac-Man eats the food in the cell that it enters."""
    return Turn(visit, turn.food - {visit.cell})


def list_next_turns(game: Game, turn: Turn) -> tuple[Turn, ...]:
    """One turn, or none if the game ends here."""
    following = find_way(game, turn)[1:2]
    return tuple(take_step(turn, visit) for visit in following)


def advance(
    game: Game, turns: tuple[Turn, ...], _: tuple[Turn, ...],
) -> tuple[Turn, ...]:
    return list_next_turns(game, turns[0])


def play(game: Game) -> Iterator[Turn]:
    initial = (start_turn(game),)
    for turns in accumulate(repeat(initial), partial(advance, game)):
        if len(turns) == 0:
            return
        yield turns[0]

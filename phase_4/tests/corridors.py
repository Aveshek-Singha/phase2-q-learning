"""A corridor with six cells and one ghost for the tests."""
from food_search import FoodSearch
from geometry import place_actor
from ghosts import Track
from layout import Maze
from maze import find_exits
from search import find_path
from shapes import Cell, Point
from world import Game, Limits, Visit, World

CELLS = tuple(Cell(0, column) for column in range(6))
EXITS = {cell: find_exits(frozenset(CELLS), cell) for cell in CELLS}
LIMITS = Limits(horizon=10, escape=4)
TICKS = 20


def stand_at(column: int) -> Track:
    return (place_actor(CELLS[column]),) * TICKS


def hide_from(column: int) -> Track:
    """The ghost stays far below this column."""
    return (Point(place_actor(CELLS[column]).left, 900),) * TICKS


def create_world(track: Track, start: int = 0, *food: int) -> World:
    goals = frozenset(CELLS[column] for column in food)
    return World(Maze(CELLS[start], EXITS, goals), (track,))


def create_game(track: Track, start: int, *food: int) -> Game:
    return Game(create_world(track, start, *food), LIMITS)


def create_search(track: Track, start: int, *food: int) -> FoodSearch:
    world = create_world(track, start, *food)
    visit = Visit(world.maze.start, 0)
    return FoodSearch(world, visit, world.maze.food, LIMITS)


def list_columns(problem: FoodSearch) -> tuple[int, ...]:
    """The columns of the planned path."""
    return tuple(visit.cell.column for visit in find_path(problem).path)

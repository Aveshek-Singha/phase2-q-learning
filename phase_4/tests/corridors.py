"""A corridor with six cells and one ghost for the tests."""
from food_search import FoodSearch
from geometry import place_actor
from ghosts import Track
from layout import Maze
from maze import find_exits
from search import find_path
from shapes import Cell, Point
from world import Limits, Visit, World

CELLS = tuple(Cell(0, column) for column in range(6))
EXITS = {cell: find_exits(frozenset(CELLS), cell) for cell in CELLS}
LIMITS = Limits(horizon=10, escape=4)
TICKS = 20


def stand_at(column: int) -> Track:
    return (place_actor(CELLS[column]),) * TICKS


def hide_from(column: int) -> Track:
    """The ghost stays far below this column."""
    return (Point(place_actor(CELLS[column]).left, 900),) * TICKS


def create_world(track: Track) -> World:
    return World(Maze(CELLS[0], EXITS, frozenset()), (track,))


def create_search(track: Track, start: int, *food: int) -> FoodSearch:
    goals = frozenset(CELLS[column] for column in food)
    visit = Visit(CELLS[start], 0)
    return FoodSearch(create_world(track), visit, goals, LIMITS)


def list_columns(problem: FoodSearch) -> tuple[int, ...]:
    """The columns of the planned path."""
    return tuple(visit.cell.column for visit in find_path(problem).path)

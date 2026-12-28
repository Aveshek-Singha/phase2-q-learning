"""The saved maze and small ghosts for the tests."""
from blueprint_file import load_blueprint
from ghosts import Ghost, Leg
from layout import Blueprint
from maze import build_maze
from rules import MAZE_FILE
from shapes import Box, Point

BLUEPRINT = load_blueprint(MAZE_FILE)
MAZE = build_maze(BLUEPRINT)
PINKY, BLINKY, INKY, CLYDE = BLUEPRINT.ghosts
# Three steps to the right, then two down. The first lap has only one
# step to the right.
CORNER = Ghost("Corner", Point(0, 0), 0, (Leg(5, 0, 2), Leg(0, 7, 1)))
# The left edge of this wall is 10 pixels away from the corner ghost.
WALL = Box(42, 0, 6, 100)


def change_ghost(ghost: Ghost) -> Blueprint:
    """Replace all ghosts of the saved maze by this one."""
    return BLUEPRINT._replace(ghosts=(ghost,))

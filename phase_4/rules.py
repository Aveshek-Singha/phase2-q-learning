"""Fixed measures of the maze in the linked Pac-Man skeleton."""
from pathlib import Path

# Rows and columns of the maze.
SIDE = 19
# Pixels between two neighboring cells.
STEP = 30
# Width and height of Pac-Man and of every ghost in pixels.
ACTOR = 32
# Left and top edge of an actor in the first row and column.
ORIGIN_LEFT, ORIGIN_TOP = 17, 19

ROOT = Path(__file__).resolve().parent
MAZE_FILE = ROOT / "maze.json"
CONFIG_FILE = ROOT / "config.json"

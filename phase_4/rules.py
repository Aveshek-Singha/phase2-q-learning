"""Fixed measures of the skeleton, the files and the log format."""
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
PROJECT = ROOT.parent
# This folder holds the JSON reader and the error type.
SHARED = PROJECT / "phase_2"
DEMO_ENTRY = ROOT / "showcase.py"
IMPORT_PATH = "PYTHONPATH"
# Without the project folder, so that the log shows no private path.
OUTPUTS = Path("outputs") / ROOT.name
FILM_NAME = "pac_man.gif"
LOG_FORMAT = "%(asctime)s [%(levelname)s] %(name)s: %(message)s"

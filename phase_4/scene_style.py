"""Colors, sizes and speed of the demo."""
from math import cos, pi, sin
from types import MappingProxyType

from matplotlib import rcParams

from look import Look

WINDOW_TITLE = "Pac-Man with A*"
# The window needs no buttons, and no key may close or change it.
WINDOW_SETTINGS = MappingProxyType({
    **dict.fromkeys(rcParams.find_all("keymap"), ""), "toolbar": "None",
})
# The skeleton shows one picture for each tick, 10 in a second.
FRAMES_PER_TICK = 2
FRAMES_PER_SECOND = 20
# How often the last picture is repeated.
LAST_FRAMES = 40
# Seconds between two pictures in the window. Drawing takes time too.
PAUSE = 0.02

# Width and height in inches. The caption stands above the maze.
WIDTH, HEIGHT = 4.4, 4.75
WINDOW_DPI, FILE_DPI = 100, 80
MAZE_AREA = (0.0, 0.0, 1.0, WIDTH / HEIGHT)
# The outer walls end at this pixel.
MAZE_SIZE = 606
CAPTION_PLACE = (0.5, 0.96)
CAPTION_SIZE = 11

BACKGROUND, TEXT_COLOR = "#0b0f1f", "#ffffff"
WALL_COLOR, GATE_COLOR = "#4d63ff", "#ffffff"
PAC_MAN_COLOR = "#ffd800"
# In the order of maze.json: Pinky, Blinky, Inky and Clyde.
GHOST_COLORS = "#ff9ad5", "#ff3b30", "#3fd8ff", "#ff9f2e"
FOOD_LOOK = Look("o", "#ffe2a8", 3, 2)
WAY_LOOK = Look("-", "#38d27a", 2, 3)
ACTOR_LAYER = 4
EYE_LOOK = Look("o", "#ffffff", 3, 5)
LOOKS = FOOD_LOOK, WAY_LOOK, EYE_LOOK

# Pixels. The actors look a little smaller than they are.
RADIUS = 14
# Half of the open mouth in degrees.
MOUTH = 35
FULL_TURN = 360
EYES = (-5, -3), (5, -3)
# A ghost has a round head above a skirt with three points.
HEAD_PARTS = 12
HEAD_ANGLES = tuple(
    pi + part * pi / HEAD_PARTS for part in range(HEAD_PARTS + 1)
)
HEAD = tuple(
    (RADIUS * cos(angle), RADIUS * sin(angle)) for angle in HEAD_ANGLES
)
# The folds between the points end higher.
HALF, FOLD = RADIUS / 2, 8
SKIRT = (
    (RADIUS, RADIUS), (HALF, FOLD), (0, RADIUS), (-HALF, FOLD),
    (-RADIUS, RADIUS),
)
GHOST_OUTLINE = *HEAD, *SKIRT

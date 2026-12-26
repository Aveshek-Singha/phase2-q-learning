"""Hold the names, colors and sizes shared by the rover charts."""
from chart_data import Mark
from fleet import Kind
from plot_style import GRIDLINE, LIGHT_FILL, LINE_COLOR, MUTED

# Both pairs of colors pass the checks for color blindness.
SECOND_COLOR = "#d9581f"
KIND_NAMES = {Kind.TYPE_A: "Type A", Kind.TYPE_B: "Type B"}
# The panels of the training chart, in the order of a rate.
TITLES = (
    "Reward per window, all rovers", "Collisions per window",
    "Chance of a random action",
)
ENTRY_LABEL = "lake entries of all its rovers"
# In the order in which entries are counted.
ENTRY_LINES = (
    ("Entered a dry lake", SECOND_COLOR),
    ("Entered a flooded lake", LINE_COLOR),
)
# Whether the lake is flooded.
STATE_NAMES = {False: "dry", True: "flooded"}
STATE_FILLS = {False: GRIDLINE, True: LIGHT_FILL}
# Whether the rover carries a sample. No other chart uses these colors.
LOAD_NAMES = {False: "On the way out", True: "On the way back"}
LOAD_COLORS = {False: "#6a4ce2", True: "#008a17"}
STAY_NAME = "Dot: stays in its cell"
# Whether the run passed.
RUN_MARKS = {
    True: Mark("o", LINE_COLOR, "Passed"),
    False: Mark("x", MUTED, "Failed"),
}
# Distances on a map are shares of one cell. Names keep off the routes.
NAME_OFFSETS = {Kind.TYPE_A: (-0.44, -0.35), Kind.TYPE_B: (0.55, 0)}
LANE = 0.13
ARROW_GAP = 0.18
ARROW_WIDTH = 0.05
# Training windows per point of the curves.
CHART_INTERVAL = 50

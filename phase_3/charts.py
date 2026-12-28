"""Describe the data, names and sizes of the courier charts."""
from typing import NamedTuple

from plot_style import LINE_COLOR, LINE_WIDTH


class Rate(NamedTuple):
    """The training at one point, compared with the point before.

    Collisions are a total. Deliveries count per 1,000 steps and the
    loss is a mean per update.
    """

    steps: int
    collisions: int
    deliveries: float
    loss: float


type Rates = tuple[Rate, ...]


class Arrow(NamedTuple):
    """The cell before and after the best move."""

    start: int
    end: int


type Arrows = tuple[Arrow, ...]
# The arrow of each cell.
type Ways = dict[int, Arrow]


class Lane(NamedTuple):
    """The best moves of couriers with the same load.

    The route follows them from the start of the trip. It ends at the
    target, or where it would repeat.
    """

    arrows: Arrows
    route: Arrows
    target: int



# One point of the training curves covers this many runs.
RUNS_PER_POINT = 50
# Deliveries are counted per this many steps.
STEP_UNIT = 1_000
# The panels of the training chart, in the order of a rate.
TITLES = (
    "Collisions so far", "Deliveries per 1,000 steps", "Mean loss per update",
)
# Both pairs of colors pass the checks for color blindness.
LIMIT_COLOR = "#d9581f"
LIMIT_LABEL = "Limit of the assignment"
TARGET_LABEL = "Required by the assignment"
RUN_LABEL = "One training"
# Whether the courier carries an item.
LOAD_COLORS = {True: LINE_COLOR, False: LIMIT_COLOR}
LOAD_NAMES = {True: "With an item, to B", False: "Without an item, to A"}
OTHER_MOVES = "Best move in the other cells"
BUMP_NAME = "Dot: walks into the wall"
OTHER_COLOR = "#b8b8b8"
ROUTES_TITLE = "Both ways of a courier"
# Distances on the board are shares of one cell or points.
SIDE = 0.12
ARROW_GAP = 7
# In points from the middle of the cell.
CORNER = (-15, 13)
ARROW_STYLE = {
    "arrowstyle": "-|>", "linewidth": LINE_WIDTH, "shrinkA": ARROW_GAP,
    "shrinkB": ARROW_GAP,
}
# The comparison has only two rows, so it is a low figure.
ROW_FIGURE = (13.5, 3.2)
PERCENT = 100
SHARE_TICKS = range(70, 101, 5)
# Between a dot and its name, in percent like the axis.
NAME_GAP = 0.3

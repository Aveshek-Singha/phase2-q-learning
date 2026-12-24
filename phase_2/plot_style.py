"""Hold the colors, sizes and label type shared by the charts."""
from typing import NamedTuple

type Point = tuple[int, int]
DPI = 120
FIGURE_SIZE = (13.5, 5.3)
SURFACE = "#ffffff"
INK = "#191919"
MUTED = "#666666"
GRIDLINE = "#e7e7e7"
LINE_COLOR = "#257de0"
LIGHT_FILL = "#cce3fd"
DARK_FILL = "#0e3d7e"
LINE_WIDTH = 2
MARKER_SIZE = 8
SMALL_TEXT = 9
TITLE_TEXT = 11
CLEAR = "none"
CENTER = (0, 0)
ABOVE = (0, 14)
BELOW = (0, -15)
REWARD_WINDOW = 100
STAGES = 3
PANELS = 3
MARGIN = 0.1
HALF_CELL = 0.5
LABEL_PADDING = 1
# White text is easier to read above this share of the color scale.
DARK_SHARE = 0.6


class Label(NamedTuple):
    """Offset is the distance in points from the labeled position."""

    text: str
    offset: tuple[int, int]
    color: str = INK
    background: str = SURFACE

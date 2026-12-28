"""Draw the best moves of the couriers for one layout."""
from collections.abc import Sequence

import numpy as np
from matplotlib.artist import Artist
from matplotlib.axes import Axes
from matplotlib.figure import Figure
from matplotlib.lines import Line2D
from matplotlib.patches import Patch

from chart_axes import (
    add_label, add_legend, create_figure, locate, show_board, style_axis,
)
from charts import (
    ARROW_STYLE, BUMP_NAME, CORNER, LOAD_COLORS, LOAD_NAMES, OTHER_COLOR,
    OTHER_MOVES, ROUTES_TITLE, SIDE, Arrow, Arrows, Lane,
)
from exam import Policy
from lanes import create_lane
from plot_style import (
    LIGHT_FILL, MARKER_SIZE, MUTED, PANELS, Label,
)
from rules import SIZE
from shuttle import Layout, Place


def draw_arrow(axis: Axes, arrow: Arrow, color: str) -> None:
    """Keep to one side, so that both directions stay visible."""
    start, end = (np.array(locate(cell, SIZE)) for cell in arrow)
    side = (end - start)[::-1] * (-SIDE, SIDE)
    look = ARROW_STYLE | {"color": color}
    axis.annotate("", end + side, start + side, arrowprops=look)


def draw_bump(axis: Axes, arrow: Arrow, color: str) -> None:
    point = locate(arrow.start, SIZE)
    axis.plot(*point, "o", color=color, markersize=MARKER_SIZE)


def draw_arrows(axis: Axes, arrows: Arrows, color: str) -> None:
    for arrow in arrows:
        draw = draw_bump if arrow.start == arrow.end else draw_arrow
        draw(axis, arrow, color)


def show_places(axis: Axes, layout: Layout) -> None:
    for place, cell in zip(Place, layout, strict=True):
        label = Label(place, CORNER, background=LIGHT_FILL)
        add_label(axis, locate(cell, SIZE), label)
    show_board(axis, SIZE)


def draw_lane(axis: Axes, lane: Lane, has_item: bool) -> None:
    others = tuple(sorted(set(lane.arrows) - set(lane.route)))
    draw_arrows(axis, others, OTHER_COLOR)
    draw_arrows(axis, lane.route, LOAD_COLORS[has_item])
    style_axis(axis, LOAD_NAMES[has_item])


# The last panel shows only the two routes.
def draw_ways(axes: Sequence[Axes], policy: Policy, layout: Layout) -> None:
    *singles, last = axes
    for axis, has_item in zip(singles, LOAD_NAMES, strict=True):
        lane = create_lane(policy, layout, has_item)
        draw_lane(axis, lane, has_item)
        draw_arrows(last, lane.route, LOAD_COLORS[has_item])
    style_axis(last, ROUTES_TITLE)


def create_keys() -> list[Artist]:
    colors = *LOAD_COLORS.values(), OTHER_COLOR
    names = *LOAD_NAMES.values(), OTHER_MOVES
    bump = Line2D([], [], color=MUTED, marker="o", ls="", label=BUMP_NAME)
    pairs = zip(colors, names, strict=True)
    return [*(Patch(color=color, label=name) for color, name in pairs), bump]


def draw_lanes(policy: Policy, layout: Layout) -> Figure:
    figure = create_figure("Best moves for one layout")
    draw_ways(figure.subplots(1, PANELS), policy, layout)
    for axis in figure.axes:
        show_places(axis, layout)
    add_legend(figure, create_keys())
    return figure

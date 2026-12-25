"""Draw the moves of a policy as arrows on the board."""
import numpy as np
from matplotlib.artist import Artist
from matplotlib.axes import Axes
from matplotlib.colors import ListedColormap
from matplotlib.figure import Figure
from matplotlib.lines import Line2D
from matplotlib.patches import Patch

from chart_axes import (
    add_legend, create_figure, locate, show_board, style_axis,
)
from chart_data import Map, Panel
from fleet import Move
from plot_style import (
    GRIDLINE, INK, MARKER_SIZE, MUTED, SMALL_TEXT, SURFACE,
)
from policy_maps import create_arrow, is_stay, list_maps
from rover_style import (
    ARROW_WIDTH, KIND_NAMES, LOAD_COLORS, LOAD_NAMES, NAME_OFFSETS,
    STATE_FILLS, STATE_NAMES, STAY_NAME,
)
from settings import Rovers
from values import Policy


def draw_policy(lake: Rovers, policy: Policy) -> Figure:
    figure = create_figure("Learned moves in every reachable situation")
    maps = list_maps(lake, policy)
    for axis, chart in zip(figure.subplots(1, len(maps)), maps):
        draw_map(axis, chart)
    add_legend(figure, create_keys())
    return figure


def create_keys() -> list[Artist]:
    stay = Line2D([], [], color=MUTED, marker="o", ls="", label=STAY_NAME)
    loads = zip(LOAD_COLORS.values(), LOAD_NAMES.values())
    return [*(Patch(color=color, label=name) for color, name in loads), stay]


def draw_map(axis: Axes, chart: Map) -> None:
    fill_board(axis, chart)
    name_places(axis, chart)
    for move in chart.moves:
        draw_move(axis, move, chart.lake.size)
    show_board(axis, chart.lake.size)
    style_axis(axis, describe_panel(chart.panel))


def describe_panel(panel: Panel) -> str:
    return f"{KIND_NAMES[panel.kind]}, lake {STATE_NAMES[panel.is_flooded]}"


def fill_board(axis: Axes, chart: Map) -> None:
    """Only the lake cell has a color."""
    size, cells = chart.lake.size, range(chart.lake.size)
    grid = np.arange(size ** 2).reshape(size, size) == chart.lake.lake
    colors = ListedColormap([SURFACE, STATE_FILLS[chart.panel.is_flooded]])
    axis.pcolormesh(cells, cells, grid, cmap=colors, edgecolors=GRIDLINE)


def list_places(chart: Map) -> dict[str, int]:
    lake, (kind, _), _ = chart
    places = {"Pad": lake.pads[kind], "Site": lake.sites[kind]}
    return places | {"Lake": lake.lake}


def name_places(axis: Axes, chart: Map) -> None:
    offset = NAME_OFFSETS[chart.panel.kind]
    for name, cell in list_places(chart).items():
        column, row = np.add(locate(cell, chart.lake.size), offset)
        axis.text(
            column, row, name, color=INK, fontsize=SMALL_TEXT, va="center",
        )


def draw_move(axis: Axes, move: Move, size: int) -> None:
    draw = draw_stay if is_stay(move) else draw_arrow
    draw(axis, move, size)


def draw_stay(axis: Axes, move: Move, size: int) -> None:
    color = LOAD_COLORS[move.start.has_sample]
    point = locate(move.start.cell, size)
    axis.plot(*point, "o", color=color, markersize=MARKER_SIZE)


def draw_arrow(axis: Axes, move: Move, size: int) -> None:
    color = LOAD_COLORS[move.start.has_sample]
    axis.quiver(
        *create_arrow(move, size), color=color, width=ARROW_WIDTH,
        angles="xy", units="xy", scale_units="xy", scale=1,
    )

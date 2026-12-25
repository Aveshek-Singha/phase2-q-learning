"""Prepare the figures, axes and labels shared by the charts."""
from collections.abc import Sequence

from matplotlib.artist import Artist
from matplotlib.axes import Axes
from matplotlib.figure import Figure

from plot_style import (
    CLEAR, FIGURE_SIZE, GRIDLINE, HALF_CELL, INK, LABEL_PADDING, LINE_COLOR,
    LINE_WIDTH, MARKER_SIZE, MUTED, SMALL_TEXT, SURFACE, TITLE_TEXT, Label,
    Point,
)


def create_figure(title: str) -> Figure:
    figure = Figure(FIGURE_SIZE, facecolor=SURFACE, layout="constrained")
    figure.suptitle(title, color=INK)
    return figure


def style_axis(axis: Axes, title: str) -> None:
    axis.set_title(title, color=INK, fontsize=TITLE_TEXT)
    axis.tick_params(colors=MUTED, labelsize=SMALL_TEXT, length=0)
    axis.xaxis.label.set_color(MUTED)
    axis.yaxis.label.set_color(MUTED)
    axis.spines[:].set_color(GRIDLINE)
    axis.set_axisbelow(True)


def show_board(axis: Axes, size: int) -> None:
    """Draw the first row on top."""
    edges = (-HALF_CELL, size - HALF_CELL)
    number_ticks(axis, size)
    axis.set(xlim=edges, ylim=edges[::-1], aspect="equal")
    axis.set(xlabel="Column", ylabel="Row")


def number_ticks(axis: Axes, size: int) -> None:
    """Number rows and columns from 1."""
    names = [str(number) for number in range(1, size + 1)]
    axis.set_xticks(range(size), names)
    axis.set_yticks(range(size), names)


def locate(cell: int, size: int) -> Point:
    """Columns run along the horizontal axis and rows down."""
    row, column = divmod(cell, size)
    return column, row


def draw_points(axis: Axes, points: tuple[Point, ...]) -> None:
    axis.plot(
        *zip(*points), "o-", color=LINE_COLOR, linewidth=LINE_WIDTH,
        markersize=MARKER_SIZE, markeredgecolor=SURFACE,
    )


def add_label(axis: Axes, point: Point, label: Label) -> None:
    axis.annotate(
        label.text, point, xytext=label.offset, textcoords="offset points",
        ha="center", va="center", fontsize=SMALL_TEXT, color=label.color,
        bbox={"fc": label.background, "ec": CLEAR, "pad": LABEL_PADDING},
    )


def add_legend(figure: Figure, keys: Sequence[Artist]) -> None:
    """Explain the marks below the charts, in one line."""
    figure.legend(handles=keys, loc="outside lower center", ncols=len(keys))

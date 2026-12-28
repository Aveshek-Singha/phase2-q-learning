"""Plot how many starts passed after each training of the comparison."""
from matplotlib.axes import Axes
from matplotlib.figure import Figure
from matplotlib.lines import Line2D

from chart_axes import add_legend, create_figure, style_axis
from charts import (
    LIMIT_COLOR, NAME_GAP, PERCENT, ROW_FIGURE,
    RUN_LABEL, SHARE_TICKS, TARGET_LABEL,
)
from plot_style import HALF_CELL, LINE_COLOR, MARKER_SIZE, SMALL_TEXT
from rules import MIN_SHARE
from study import GAMMAS, JobRow, JobRows
from verdict import calculate_share


def locate_run(row: JobRow) -> tuple[float, int]:
    share = PERCENT * calculate_share(row.passed, row.cases)
    return share, GAMMAS.index(row.gamma)


def draw_run(axis: Axes, row: JobRow) -> Line2D:
    share, place = locate_run(row)
    name = axis.text(share + NAME_GAP, place, f"seed {row.seed}")
    name.set(fontsize=SMALL_TEXT, verticalalignment="center")
    mark, = axis.plot(share, place, "o", color=LINE_COLOR, label=RUN_LABEL)
    mark.set_markersize(MARKER_SIZE)
    return mark


def draw_target(axis: Axes) -> Line2D:
    share = PERCENT * MIN_SHARE
    return axis.axvline(share, color=LIMIT_COLOR, label=TARGET_LABEL)


def show_discounts(axis: Axes) -> None:
    """The first discount is on top."""
    names = [f"Discount {gamma}" for gamma in GAMMAS]
    axis.set_yticks(range(len(GAMMAS)), names)
    axis.set_ylim(len(GAMMAS) - HALF_CELL, -HALF_CELL)


def show_shares(axis: Axes) -> None:
    axis.set_xticks(SHARE_TICKS)
    axis.xaxis.set_major_formatter("{x:.0f}%")
    style_axis(axis, "Each dot is the weakest of three turn orders")


def draw_runs(axis: Axes, rows: JobRows) -> list[Line2D]:
    """Return the marks that the legend explains."""
    *_, mark = (draw_run(axis, row) for row in rows)
    show_discounts(axis)
    show_shares(axis)
    return [draw_target(axis), mark]


def draw_discounts(rows: JobRows) -> Figure:
    figure = create_figure("Passed starts at B after each training")
    figure.set_size_inches(ROW_FIGURE)
    add_legend(figure, draw_runs(figure.subplots(), rows))
    return figure

"""Plot how the couriers change during the training."""
from collections.abc import Sequence

from matplotlib.axes import Axes
from matplotlib.figure import Figure
from matplotlib.lines import Line2D

from chart_axes import add_legend, create_figure, style_axis
from charts import LIMIT_COLOR, LIMIT_LABEL, TITLES, Rates
from plot_style import GRIDLINE, LINE_COLOR, LINE_WIDTH
from rules import MAX_COLLISIONS


def show_numbers(axis: Axes) -> None:
    """Always show zero. Only the rewards can be below it."""
    axis.grid(axis="y", color=GRIDLINE)
    axis.set_ylim(bottom=min(0, axis.dataLim.y0))
    axis.xaxis.set_major_formatter("{x:,.0f}")
    axis.yaxis.set_major_formatter("{x:,.0f}")
    axis.set_xlabel("Training steps of all couriers")


def draw_lines(axes: Sequence[Axes], rates: Rates) -> None:
    steps, *lines = zip(*rates)
    for axis, values, title in zip(axes, lines, TITLES, strict=True):
        axis.plot(steps, values, color=LINE_COLOR, linewidth=LINE_WIDTH)
        show_numbers(axis)
        style_axis(axis, title)


def draw_limit(axis: Axes) -> Line2D:
    """The training must end below this line."""
    return axis.axhline(MAX_COLLISIONS, color=LIMIT_COLOR, label=LIMIT_LABEL)


def draw_training(rates: Rates) -> Figure:
    figure = create_figure("Training of the four couriers")
    axes = figure.subplots(1, len(TITLES))
    limit = draw_limit(axes[0])
    draw_lines(axes, rates)
    add_legend(figure, [limit])
    return figure

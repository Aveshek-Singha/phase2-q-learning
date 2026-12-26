"""Plot how both rover types change during training."""
from itertools import pairwise
from math import nan

from matplotlib.axes import Axes
from matplotlib.figure import Figure

from chart_axes import create_figure, style_axis
from chart_data import Rate, Rates, Samples
from plot_style import GRIDLINE, LINE_COLOR, LINE_WIDTH, PANELS
from rover_style import TITLES
from training import Sample


def create_rate(before: Sample, after: Sample) -> Rate:
    windows, counts = after.window - before.window, after.counts
    means = counts.reward / windows, counts.collisions / windows
    return Rate(after.window, *means, after.chance)


def list_rates(samples: Samples) -> Rates:
    """The first sample comes before training, so it has no means."""
    first = Rate(samples[0].window, nan, nan, samples[0].chance)
    return first, *(create_rate(*pair) for pair in pairwise(samples))


def draw_training(rates: Rates) -> Figure:
    figure = create_figure("Training of both rover types together")
    windows, *lines = zip(*rates)
    for axis, values, title in zip(figure.subplots(1, PANELS), lines, TITLES):
        axis.plot(windows, values, color=LINE_COLOR, linewidth=LINE_WIDTH)
        show_windows(axis, title)
    return figure


def show_windows(axis: Axes, title: str) -> None:
    """Always show zero, so that heights can be compared."""
    axis.grid(axis="y", color=GRIDLINE)
    axis.axhline(0, color=GRIDLINE, zorder=0)
    axis.set_xlabel("Training windows")
    style_axis(axis, title)

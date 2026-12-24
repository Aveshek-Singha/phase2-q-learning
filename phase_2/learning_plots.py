"""Plot learning progress next to the final result for each pickup."""
import numpy as np
from matplotlib.axes import Axes
from matplotlib.figure import Figure

from chart_axes import add_label, create_figure, draw_points, style_axis
from item_plots import draw_items
from journey import Check, Progress
from plot_style import (
    ABOVE, GRIDLINE, LINE_COLOR, LINE_WIDTH, MARGIN, PANELS, REWARD_WINDOW,
    Label,
)
from transport_eval import summarize


def draw_learning(run: Progress) -> Figure:
    figure = create_figure("Learning progress and final test")
    left, middle, right = figure.subplots(ncols=PANELS)
    plot_deliveries(left, run.checks)
    plot_rewards(middle, tuple(trip.path.reward for trip in run.trips))
    draw_items(right, run.checks[-1])
    return figure


def plot_deliveries(axis: Axes, checks: tuple[Check, ...]) -> None:
    rows = tuple(summarize(check) for check in checks)
    points = tuple((row.episodes, row.delivered) for row in rows)
    draw_points(axis, points)
    for point in points:
        add_label(axis, point, Label(str(point[-1]), ABOVE))
    show_episodes(axis, f"Test pairs delivered, out of {rows[0].cases}")


def show_episodes(axis: Axes, title: str) -> None:
    axis.grid(axis="y", color=GRIDLINE)
    axis.margins(MARGIN)
    axis.set_xlabel("Training episodes")
    style_axis(axis, title)


def average_rewards(rewards: tuple[int, ...], window: int) -> list[float]:
    """Average each full window of consecutive episodes."""
    weights = np.full(window, 1 / window)
    return [float(mean) for mean in np.convolve(rewards, weights, "valid")]


def plot_rewards(axis: Axes, rewards: tuple[int, ...]) -> None:
    window = min(REWARD_WINDOW, len(rewards))
    episodes = range(window, len(rewards) + 1)
    averages = average_rewards(rewards, window)
    axis.plot(episodes, averages, color=LINE_COLOR, linewidth=LINE_WIDTH)
    show_episodes(axis, f"Training reward, mean of last {window} episodes")

"""Draw the same long trip at different stages of training."""
import numpy as np
from matplotlib.axes import Axes
from matplotlib.figure import Figure

from chart_axes import (
    add_label, create_figure, draw_points, locate, show_board, style_axis,
)
from journey import Check, Layout, Progress, Trip
from plot_style import ABOVE, BELOW, GRIDLINE, STAGES, Label
from transport import is_delivered
from transport_eval import count_steps, measure_trip


def draw_routes(run: Progress) -> Figure:
    figure = create_figure("One long trip at different training stages")
    stages = select_stages(run.checks)
    for index, check in enumerate(stages, 1):
        axis = figure.add_subplot(1, len(stages), index)
        plot_stage(axis, check)
    return figure


def plot_stage(axis: Axes, check: Check) -> None:
    trip = find_long_trip(check)
    plot_route(axis, trip)
    label_steps(axis, trip)
    label_places(axis, trip.layout)
    show_board(axis, trip.layout.board.size)
    style_axis(axis, describe_result(check.episode, trip))


def select_stages(checks: tuple[Check, ...]) -> tuple[Check, ...]:
    """Keep the first and last checks and one from the middle."""
    count = min(STAGES, len(checks))
    places = np.linspace(0, len(checks) - 1, count).astype(int)
    return tuple(checks[place] for place in places)


def find_long_trip(check: Check) -> Trip:
    """Pick the first trip whose shortest route is the longest."""
    return max(check.trips, key=measure_trip)


def describe_result(episode: int, trip: Trip) -> str:
    result = "delivered" if is_delivered(*trip) else "not delivered"
    return f"{episode} episodes: {result}, moves: {count_steps(trip)}"


def plot_route(axis: Axes, trip: Trip) -> None:
    size = trip.layout.board.size
    points = tuple(locate(cell, size) for cell in trip.path.cells)
    draw_points(axis, points)
    axis.grid(color=GRIDLINE)


def label_steps(axis: Axes, trip: Trip) -> None:
    """Number each visited cell with the moves that reached it."""
    cells, size = trip.path.cells, trip.layout.board.size
    for cell in dict.fromkeys(cells):
        label = Label(label_visits(cells, cell), ABOVE)
        add_label(axis, locate(cell, size), label)


def label_visits(cells: tuple[int, ...], cell: int) -> str:
    visits = tuple(move for move, place in enumerate(cells) if place == cell)
    has_long_stay = visits[-1] - visits[0] == len(visits) - 1 > 1
    if has_long_stay:
        return f"{visits[0]}–{visits[-1]}"
    return ", ".join(map(str, visits))


def label_places(axis: Axes, layout: Layout) -> None:
    board, item, start = layout
    places = {"Start": start, "Item": item, "Goal": board.goal}
    for name, cell in places.items():
        add_label(axis, locate(cell, board.size), Label(name, BELOW))

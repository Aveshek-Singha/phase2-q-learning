"""Show whether the policy works for every pickup cell."""
import numpy as np
from matplotlib.axes import Axes
from matplotlib.colors import LinearSegmentedColormap

from artifacts import Results
from chart_axes import add_label, locate, show_board, style_axis
from journey import Check, Summary
from plot_style import (
    CENTER, CLEAR, DARK_FILL, DARK_SHARE, INK, LIGHT_FILL, SURFACE, Label,
)
from settings import Transport
from transport_eval import summarize


def draw_items(axis: Axes, check: Check) -> None:
    board = check.trips[0].layout.board
    results = summarize_items(check, board.size ** 2)
    draw_cells(axis, results, board)
    label_cells(axis, results, board)
    show_board(axis, board.size)
    style_axis(axis, "Starts delivered and longest route, by pickup")


def summarize_items(check: Check, cells: int) -> Results:
    groups = (
        tuple(trip for trip in check.trips if trip.layout.item == item)
        for item in range(cells)
    )
    return tuple(summarize(Check(check.episode, group)) for group in groups)


def has_failure(result: Summary) -> bool:
    return result.delivered < result.cases


def measure_color(result: Summary) -> float:
    """Leave a cell blank when any trip to it failed."""
    return np.nan if has_failure(result) else result.worst_steps


def draw_cells(axis: Axes, results: Results, board: Transport) -> None:
    worst = np.array([measure_color(result) for result in results])
    ramp = (LIGHT_FILL, DARK_FILL)
    scale = LinearSegmentedColormap.from_list("steps", ramp)
    grid = worst.reshape(board.size, board.size)
    axis.imshow(grid, cmap=scale, vmin=0, vmax=board.test_limit)


def label_cells(axis: Axes, results: Results, board: Transport) -> None:
    for cell, result in enumerate(results):
        point = locate(cell, board.size)
        add_label(axis, point, create_label(result, board))


def create_label(result: Summary, board: Transport) -> Label:
    counts = f"{result.delivered}/{result.cases}"
    if has_failure(result):
        return Label(f"{counts}\nfailed", CENTER, INK, CLEAR)
    is_dark = result.worst_steps > DARK_SHARE * board.test_limit
    color = SURFACE if is_dark else INK
    return Label(f"{counts}\nmax {result.worst_steps}", CENTER, color, CLEAR)

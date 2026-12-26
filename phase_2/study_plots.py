"""Plot which training runs of the comparison passed."""
import numpy as np
from matplotlib.axes import Axes
from matplotlib.figure import Figure

from chart_axes import add_legend, create_figure, style_axis
from chart_data import Grid, Mark
from plot_style import MARKER_SIZE, Point
from rover_style import RUN_MARKS
from study import Job, JobResults
from training import Method


def create_grid(results: JobResults) -> Grid:
    gammas = {row.job.candidate.gamma for row in results}
    seeds = {row.job.seed for row in results}
    return Grid(tuple(sorted(gammas)), tuple(sorted(seeds)))


def find_place(grid: Grid, job: Job) -> Point:
    column = grid.gammas.index(job.candidate.gamma)
    return column, grid.seeds.index(job.seed)


def draw_comparison(results: JobResults) -> Figure:
    figure = create_figure("Every training run of the comparison")
    axes = figure.subplots(1, len(Method), sharey=True)
    for axis, method in zip(axes, Method):
        plot_method(axis, results, method)
    add_legend(figure, axes[0].lines)
    return figure


def plot_method(axis: Axes, results: JobResults, method: Method) -> None:
    grid = create_grid(results)
    rows = tuple(row for row in results if row.job.candidate.method is method)
    for is_passed, mark in RUN_MARKS.items():
        plot_runs(axis, select_places(grid, rows, is_passed), mark)
    name_runs(axis, grid)
    style_axis(axis, describe_method(method, rows))


def select_places(
    grid: Grid, results: JobResults, is_passed: bool
) -> tuple[Point, ...]:
    jobs = (row.job for row in results if row.is_passed is is_passed)
    return tuple(find_place(grid, job) for job in jobs)


def plot_runs(axis: Axes, places: tuple[Point, ...], mark: Mark) -> None:
    columns, rows = np.array(places).reshape(-1, 2).T
    axis.plot(
        columns, rows, mark.shape, color=mark.color, label=mark.label,
        markersize=MARKER_SIZE,
    )


def name_runs(axis: Axes, grid: Grid) -> None:
    gammas = [f"{gamma:.2f}" for gamma in grid.gammas]
    axis.set_xticks(range(len(gammas)), gammas)
    axis.set_yticks(range(len(grid.seeds)), map(str, grid.seeds))
    axis.set(xlabel="Discount", ylabel="Seed")


def describe_method(method: Method, rows: JobResults) -> str:
    passed = sum(row.is_passed for row in rows)
    return f"{method.capitalize()} updates: {passed} of {len(rows)} passed"

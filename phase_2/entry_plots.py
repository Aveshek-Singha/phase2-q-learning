"""Plot when the policies saved in training enter the lake."""
from matplotlib.axes import Axes
from matplotlib.figure import Figure

from chart_axes import add_legend, create_figure
from chart_data import Reading, Readings
from fleet import Kind
from lake_usage import measure_usage
from plot_style import LINE_WIDTH
from proof import LAKE_STATES
from rover_curves import show_windows
from rover_style import ENTRY_LABEL, ENTRY_LINES, KIND_NAMES
from settings import Evaluation, Rovers
from training import Sample


def read_sample(lake: Rovers, tests: Evaluation, sample: Sample) -> Reading:
    """Test the saved policy without exploration."""
    usages = measure_usage(lake, tests, sample.policy)
    return Reading(sample.window, usages)


def describe_tests(tests: Evaluation) -> str:
    """Every seed runs once from a dry and once from a flooded start."""
    runs = len(tests.seeds) * len(LAKE_STATES)
    return f"Every saved policy in {runs} test runs of {tests.ticks:,} steps"


def draw_entries(readings: Readings, tests: Evaluation) -> Figure:
    figure = create_figure(describe_tests(tests))
    axes = figure.subplots(1, len(Kind), sharey=True)
    for kind, axis in zip(Kind, axes):
        plot_usage(axis, readings, kind)
    add_legend(figure, axes[0].lines[:len(ENTRY_LINES)])
    return figure


def plot_usage(axis: Axes, readings: Readings, kind: Kind) -> None:
    windows = tuple(reading.window for reading in readings)
    lines = zip(*(reading.usages[kind] for reading in readings))
    for values, (label, color) in zip(lines, ENTRY_LINES):
        axis.plot(windows, values, color=color, label=label, lw=LINE_WIDTH)
    show_windows(axis, f"{KIND_NAMES[kind]}: {ENTRY_LABEL}")

"""Collect the numbers behind the curves of one training run."""
from functools import partial

from chart_data import CurveRow, Curves, Rate, Reading, Samples
from entry_plots import read_sample
from rover_curves import list_rates
from settings import Evaluation, Rovers


def measure_run(lake: Rovers, tests: Evaluation, samples: Samples) -> Curves:
    read = partial(read_sample, lake, tests)
    return Curves(list_rates(samples), tuple(map(read, samples)))


def create_row(rate: Rate, reading: Reading) -> CurveRow:
    west, north = reading.usages
    return CurveRow(*rate, *west, *north)

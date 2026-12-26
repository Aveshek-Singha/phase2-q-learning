"""Train both rover types briefly and save charts of the result.

The training is as short as the runs of the recorded comparison. The
folder also holds the settings and the numbers behind the curves. One
chart shows the recorded comparison and needs no training.
"""
import logging
from pathlib import Path

from artifacts import RESULTS, Charts, RoverFile, StudyFile
from chart_data import Curves, Samples
from chart_numbers import create_row, measure_run
from configuration import BOARD, LAKE, STUDY, TESTS
from entry_plots import draw_entries
from evidence import get_run_folder
from experiment import create_folder
from files import save_figure, write_table
from job_table import load_results
from jobs import create_short_tests
from policy_plots import draw_policy
from rover_curves import draw_training
from rover_style import CHART_INTERVAL
from settings import Evaluation, Rovers, Settings
from study_plots import draw_comparison
from train_rovers import learn_rovers
from training import LOG_FORMAT, Method


def configure_example() -> Rovers:
    """Save policies more often. This does not change the learning."""
    windows = STUDY.screen_windows
    return LAKE._replace(windows=windows, interval=CHART_INTERVAL)


def draw_charts(tests: Evaluation, curves: Curves) -> Charts:
    results = load_results(RESULTS / StudyFile.COMPARISON)
    return {
        RoverFile.TRAINING: draw_training(curves.rates),
        RoverFile.ENTRIES: draw_entries(curves.readings, tests),
        RoverFile.COMPARISON: draw_comparison(results),
    }


def save_curves(folder: Path, curves: Curves) -> None:
    write_table(folder / RoverFile.CURVES, tuple(map(create_row, *curves)))


def save_run(folder: Path, lake: Rovers, samples: Samples) -> None:
    short = create_short_tests(TESTS)
    curves = measure_run(lake, short, samples)
    save_curves(folder, curves)
    moves = {RoverFile.MOVES: draw_policy(lake, samples[-1].policy)}
    for name, figure in (draw_charts(short, curves) | moves).items():
        save_figure(folder / name, figure)


def report_rovers(folder: Path) -> None:
    lake = configure_example()
    create_folder(Settings(BOARD, lake, TESTS, STUDY), folder)
    save_run(folder, lake, learn_rovers(lake, Method.EXPECTED).samples)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format=LOG_FORMAT)
    report_rovers(get_run_folder())

"""Check that charts and numbers come from one run and stay safe."""
from logging import INFO
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

import numpy as np
from matplotlib.figure import Figure

from artifacts import RoverFile, StudyFile
from chart_data import CurveRow
from chart_numbers import create_row, measure_run
from configuration import BOARD, LAKE, STUDY, parse
from configuration import TESTS as FINAL
from jobs import create_short_tests
from policy_plots import draw_policy
from rover_evidence import configure_example, draw_charts, report_rovers
from rover_style import CHART_INTERVAL
from tests.short_run import BRIEF, RUN, create_report, read_table
from tests.studies import SHORT
from train_rovers import learn_rovers
from training import Method

CURVES = measure_run(BRIEF, SHORT, RUN)
CHARTS = draw_charts(SHORT, CURVES)
DRAW = "rover_evidence.draw_policy"
MEASURE = "rover_evidence.measure_run"


def read_heights(figure: Figure) -> list[float]:
    """Read the first line of the first panel."""
    line = figure.axes[0].lines[0]
    return [float(value) for value in np.ravel(line.get_ydata())]


class Example(TestCase):
    def test_example_differs_only_in_length_and_samples(self) -> None:
        lake = configure_example()
        sizes = lake.windows, lake.interval
        self.assertEqual(sizes, (STUDY.screen_windows, CHART_INTERVAL))
        same = lake._replace(windows=LAKE.windows, interval=LAKE.interval)
        self.assertEqual(same, LAKE)

    def test_more_samples_do_not_change_the_learning(self) -> None:
        with self.assertLogs("train_rovers", level=INFO):
            often = learn_rovers(BRIEF, Method.EXPECTED)
            once = learn_rovers(BRIEF._replace(interval=4), Method.EXPECTED)
        self.assertEqual(often.learner, once.learner)


class Showing(TestCase):
    def test_charts_show_these_numbers(self) -> None:
        reward = read_heights(CHARTS[RoverFile.TRAINING])
        self.assertEqual(reward[1:], [-25, 40])
        dry = [reading.usages[0].dry for reading in CURVES.readings]
        self.assertEqual(read_heights(CHARTS[RoverFile.ENTRIES]), dry)

    def test_study_chart_shows_the_recorded_runs(self) -> None:
        axes = CHARTS[RoverFile.COMPARISON].axes
        self.assertEqual([axis.get_title() for axis in axes], [
            "Sampled updates: 0 of 15 passed",
            "Expected updates: 10 of 15 passed",
        ])


class Saving(TestCase):
    def test_folder_holds_charts_numbers_and_settings(self) -> None:
        with create_report() as folder:
            names = {path.name for path in folder.iterdir()}
            used = parse(folder / StudyFile.SETTINGS)
        self.assertEqual(names, {*RoverFile, StudyFile.SETTINGS})
        self.assertEqual(used, (BOARD, BRIEF, FINAL, STUDY))

    def test_table_holds_the_numbers_of_this_run(self) -> None:
        with create_report() as folder:
            table = read_table(folder / RoverFile.CURVES)
        samples = learn_rovers(BRIEF, Method.EXPECTED).samples
        curves = measure_run(BRIEF, create_short_tests(FINAL), samples)
        rows = [list(map(str, create_row(*pair))) for pair in zip(*curves)]
        self.assertEqual(table, [list(CurveRow._fields), *rows])

    def test_curves_use_the_short_test(self) -> None:
        with patch(MEASURE, wraps=measure_run) as spy, create_report():
            _, tests, _ = spy.call_args.args
        self.assertEqual(tests, create_short_tests(FINAL))

    def test_map_shows_the_last_policy(self) -> None:
        last = learn_rovers(BRIEF, Method.EXPECTED).samples[-1].policy
        with patch(DRAW, wraps=draw_policy) as spy, create_report():
            spy.assert_called_once_with(BRIEF, last)

    def test_existing_folder_is_never_reused(self) -> None:
        with TemporaryDirectory() as folder:
            with self.assertRaises(FileExistsError):
                report_rovers(Path(folder))
            self.assertEqual(list(Path(folder).iterdir()), [])

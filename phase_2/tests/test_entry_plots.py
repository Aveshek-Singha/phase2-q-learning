"""Check that every line shows its own type and lake state."""
from unittest import TestCase

import numpy as np
from matplotlib.lines import Line2D

from chart_data import Reading, Usage
from entry_plots import draw_entries, read_sample
from lake_usage import measure_usage
from tests.constants import FLEET
from tests.policies import CAREFUL
from tests.studies import SHORT
from training import Counts, Sample

# Every number differs, so swapped lines cannot stay hidden.
READINGS = (
    Reading(0, (Usage(1, 2), Usage(3, 4))),
    Reading(50, (Usage(5, 6), Usage(7, 8))),
)
DRY, FLOODED = "Entered a dry lake", "Entered a flooded lake"


def read_line(line: Line2D) -> tuple[str, list[list[float]]]:
    return str(line.get_label()), np.asarray(line.get_xydata()).tolist()


class Entries(TestCase):
    def test_reading_tests_the_saved_policy(self) -> None:
        sample = Sample(50, 0.5, Counts(), CAREFUL)
        usages = measure_usage(FLEET, SHORT, CAREFUL)
        reading = read_sample(FLEET, SHORT, sample)
        self.assertEqual(reading, Reading(50, usages))

    def test_lines_belong_to_their_type_and_state(self) -> None:
        axes = draw_entries(READINGS, SHORT).axes
        lines = [dict(map(read_line, axis.lines[:2])) for axis in axes]
        west = {DRY: [[0, 1], [50, 5]], FLOODED: [[0, 2], [50, 6]]}
        north = {DRY: [[0, 3], [50, 7]], FLOODED: [[0, 4], [50, 8]]}
        self.assertEqual(lines, [west, north])

    def test_title_tells_how_long_the_test_was(self) -> None:
        tests = SHORT._replace(seeds=(1, 2, 3), ticks=2500)
        title = "Every saved policy in 6 test runs of 2,500 steps"
        self.assertEqual(draw_entries(READINGS, tests).get_suptitle(), title)

    def test_panels_and_legend_name_what_they_show(self) -> None:
        figure = draw_entries(READINGS, SHORT)
        titles = [axis.get_title() for axis in figure.axes]
        ending = "lake entries of all its rovers"
        self.assertEqual(titles, [f"Type A: {ending}", f"Type B: {ending}"])
        texts = [text.get_text() for text in figure.legends[0].get_texts()]
        self.assertEqual(texts, [DRY, FLOODED])

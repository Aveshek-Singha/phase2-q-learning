"""Check that every run of the comparison has the right mark."""
from functools import partial
from unittest import TestCase

import numpy as np
from matplotlib.axes import Axes

from study import Candidate, Faults, Job, JobResult
from study_plots import create_grid, draw_comparison, find_place
from training import Method

GAMMAS, SEEDS = (0.99, 0.92, 0.96, 0.9, 0.94), (83, 17, 41, 97, 5)
CLEAN = Faults(0, 0, 0, 0, 0)


def create_run(candidate: Candidate, seed: int, is_passed: bool) -> JobResult:
    return JobResult(Job(candidate, seed, 40), is_passed, 0, 0, CLEAN)


# The lowest discount fails with sampled updates. The order is mixed.
LOW, HIGH = Candidate(Method.SAMPLED, 0.9), Candidate(Method.SAMPLED, 0.95)
OTHER = Candidate(Method.EXPECTED, 0.9)
RUNS = (
    create_run(HIGH, 5, True), create_run(LOW, 5, False),
    create_run(LOW, 3, False), create_run(OTHER, 3, True),
)


def read_marks(axis: Axes) -> dict[str, list[list[float]]]:
    return {
        str(line.get_label()): np.asarray(line.get_xydata()).tolist()
        for line in axis.lines
    }


class Comparison(TestCase):
    def test_grid_is_sorted(self) -> None:
        rates = map(partial(Candidate, Method.SAMPLED), GAMMAS)
        rows = tuple(create_run(rate, 5, False) for rate in rates)
        self.assertEqual(create_grid(rows).gammas, tuple(sorted(GAMMAS)))
        rows = tuple(create_run(LOW, seed, False) for seed in SEEDS)
        self.assertEqual(create_grid(rows).seeds, tuple(sorted(SEEDS)))

    def test_place_counts_discounts_and_then_seeds(self) -> None:
        grid = create_grid(RUNS)
        self.assertEqual(find_place(grid, RUNS[0].job), (1, 1))
        self.assertEqual(find_place(grid, RUNS[1].job), (0, 1))

    def test_marks_show_who_passed(self) -> None:
        sampled, expected = map(read_marks, draw_comparison(RUNS).axes)
        failed = [[0, 1], [0, 0]]
        self.assertEqual(sampled, {"Passed": [[1, 1]], "Failed": failed})
        self.assertEqual(expected, {"Passed": [[0, 0]], "Failed": []})

    def test_axes_and_titles_name_the_runs(self) -> None:
        first, second = draw_comparison(RUNS).axes
        gammas = [label.get_text() for label in first.get_xticklabels()]
        seeds = [label.get_text() for label in first.get_yticklabels()]
        self.assertEqual((gammas, seeds), (["0.90", "0.95"], ["3", "5"]))
        self.assertEqual(first.get_title(), "Sampled updates: 1 of 3 passed")
        self.assertEqual(second.get_title(), "Expected updates: 1 of 1 passed")

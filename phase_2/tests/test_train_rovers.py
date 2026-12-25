"""Check the rover training loop on short runs."""
from functools import lru_cache
from logging import INFO
from unittest import TestCase

from directions import MOVES
from settings import Rovers
from tabular import freeze
from tests.constants import FLEET
from train_rovers import create_table, learn_rovers
from training import Method, Record

SHORT = FLEET._replace(
    window=20, windows=25, interval=10, decay=0.8, floor=0.02, alpha=0.1,
    gamma=0.9,
)
LONGER = SHORT._replace(window=50, windows=60, interval=20)
RUNS = (
    (SHORT, Method.EXPECTED), (SHORT, Method.SAMPLED),
    (SHORT._replace(seed=SHORT.seed + 1), Method.EXPECTED),
)


@lru_cache(maxsize=4)
def train_once(lake: Rovers, method: Method) -> Record:
    return learn_rovers(lake, method)


class Schedule(TestCase):
    def test_table_starts_at_zero_for_every_state(self) -> None:
        table = create_table(FLEET)
        self.assertEqual(tuple(table), tuple(range(200)))
        self.assertEqual(set(table.values()), {(0.0,) * len(MOVES)})

    def test_samples_include_the_start_and_the_end(self) -> None:
        samples = train_once(SHORT, Method.EXPECTED).samples
        windows = tuple(sample.window for sample in samples)
        self.assertEqual(windows, (0, 10, 20, 25))

    def test_exploration_falls_to_its_floor(self) -> None:
        samples = train_once(SHORT, Method.EXPECTED).samples
        chances = tuple(round(sample.chance, 4) for sample in samples)
        self.assertEqual(chances, (1.0, 0.51, 0.02, 0.02))

    def test_progress_log_shows_every_later_sample(self) -> None:
        with self.assertLogs("train_rovers", level=INFO) as logs:
            samples = learn_rovers(SHORT, Method.EXPECTED).samples
        self.assertEqual(len(logs.output), len(samples) - 1)
        for line, sample in zip(logs.output, samples[1:]):
            start = f"window {sample.window}, exploration {sample.chance:.2f}"
            self.assertIn(f"{start}, {sample.counts}", line)

    def test_every_step_moves_or_delays_each_rover(self) -> None:
        lake = SHORT._replace(delay_choices=1)
        samples = train_once(lake, Method.EXPECTED).samples
        moves = tuple(sample.counts.moves for sample in samples)
        self.assertEqual(moves, (0, 800, 800, 400))


class Learning(TestCase):
    def test_same_seed_repeats_the_run(self) -> None:
        record = learn_rovers(SHORT, Method.EXPECTED)
        self.assertEqual(record, train_once(SHORT, Method.EXPECTED))

    def test_seed_and_method_change_the_table(self) -> None:
        tables = tuple(train_once(*run).learner.table for run in RUNS)
        matches = sum(tables.count(table) for table in tables)
        self.assertEqual(matches, len(RUNS))

    def test_last_sample_freezes_the_final_table(self) -> None:
        record = train_once(SHORT, Method.EXPECTED)
        policy = record.samples[-1].policy
        self.assertEqual(policy, freeze(record.learner.table))

    def test_both_types_learn_and_deliver_together(self) -> None:
        for method in Method:
            samples = train_once(LONGER, method).samples
            first, last = samples[1].counts, samples[-1].counts
            self.assertGreater(last.deliveries_a, 2 * first.deliveries_a)
            self.assertGreater(last.deliveries_b, 2 * first.deliveries_b)

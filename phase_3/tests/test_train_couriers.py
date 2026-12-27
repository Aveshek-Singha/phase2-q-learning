"""Check whole trainings on a small scale."""
from itertools import count
from logging import INFO
from unittest import TestCase

from settings import Training
from tests.practice import SHORT, create_short, stand_still
from tests.weights import copy_weights, is_same
from train_couriers import train
from training import LOG_RUNS, Record, Stop, Tally


def run_training(training: Training = SHORT, seed: int = 17) -> Record:
    learning = create_short().settings.learning._replace(seed=seed)
    settings = create_short(training).settings._replace(learning=learning)
    return train(settings, stand_still)


class Limits(TestCase):
    def test_steps_end_the_training_exactly(self) -> None:
        record = run_training()
        steps = [tally.steps for tally in record.history]
        self.assertEqual(steps, [0, 12, 24, 36, 40])
        self.assertEqual(record.stops, (Stop.STEPS,))

    def test_collisions_end_the_training(self) -> None:
        long = SHORT._replace(steps=20_000, collisions=5, rounds=40)
        record = run_training(long)
        self.assertEqual(record.stops, (Stop.COLLISIONS,))
        self.assertIn(record.history[-1].collisions, (5, 6, 7))

    def test_time_ends_the_training(self) -> None:
        quick = create_short(SHORT._replace(seconds=20)).settings
        record = train(quick, count().__next__)
        self.assertEqual(record.stops, (Stop.TIME,))
        self.assertGreaterEqual(record.seconds, 20)
        self.assertLess(record.history[-1].steps, 20)


class Repetition(TestCase):
    def test_record_holds_the_network_that_learned(self) -> None:
        """Without a sync the target would keep the first weights."""
        record = run_training(SHORT._replace(sync=1_000))
        first = copy_weights(create_short().networks.online)
        self.assertFalse(is_same(first, copy_weights(record.network)))

    def test_same_seed_repeats_the_training(self) -> None:
        first, second = run_training(), run_training()
        self.assertEqual(first.history, second.history)
        weights = copy_weights(first.network), copy_weights(second.network)
        self.assertTrue(is_same(*weights))

    def test_other_seed_changes_the_training(self) -> None:
        first, other = run_training(), run_training(seed=18)
        self.assertNotEqual(first.history, other.history)


def read_log(runs: int) -> list[str]:
    """One round has four steps, so this trains for whole runs."""
    training = SHORT._replace(rounds=1, steps=4 * runs)
    with TestCase().assertLogs("train_couriers", level=INFO) as logs:
        run_training(training)
    return logs.output


class Log(TestCase):
    def test_short_training_logs_only_the_end(self) -> None:
        line, = read_log(2)
        self.assertIn("limits reached: steps, Tally(steps=8,", line)

    def test_long_training_logs_regular_totals(self) -> None:
        regular, end = read_log(LOG_RUNS + 1)
        self.assertIn("limits reached: none, Tally(steps=400,", regular)
        self.assertIn("limits reached: steps, Tally(steps=404,", end)

    def test_history_starts_empty(self) -> None:
        self.assertEqual(run_training().history[0], Tally())

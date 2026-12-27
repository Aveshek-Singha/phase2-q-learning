"""Train the shared network until a limit is reached."""
import logging
from itertools import accumulate, repeat
from time import perf_counter

from torch import set_num_threads

from budget import list_stops, measure_seconds
from configuration import SETTINGS
from runs import play_run
from settings import Settings
from trainer import create_trainer
from training import (
    LOG_FORMAT, LOG_RUNS, THREADS, Clock, History, Record, Tally, Trainer,
)


def create_record(trainer: Trainer, history: History) -> Record:
    seconds = measure_seconds(trainer.timer)
    stops = list_stops(trainer, history[-1])
    return Record(trainer.networks.online, history, seconds, stops)


def log_record(record: Record) -> None:
    logging.getLogger(__name__).info(
        "%.0f seconds, limits reached: %s, %s", record.seconds,
        ", ".join(record.stops) or "none", record.history[-1],
    )


def add_run(record: Record, trainer: Trainer) -> Record:
    """Log the totals from time to time and at the end."""
    tally = play_run(trainer, record.history[-1])
    result = create_record(trainer, (*record.history, tally))
    if any((len(record.history) % LOG_RUNS == 0, result.stops)):
        log_record(result)
    return result


def train(settings: Settings, clock: Clock = perf_counter) -> Record:
    """The same settings repeat the training unless time runs out."""
    trainer = create_trainer(settings, clock)
    first = create_record(trainer, (Tally(),))
    records = accumulate(repeat(trainer), add_run, initial=first)
    return next(record for record in records if record.stops)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format=LOG_FORMAT)
    set_num_threads(THREADS)
    train(SETTINGS)

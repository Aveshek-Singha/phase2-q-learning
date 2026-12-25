"""Train both rover types together from one empty Q-table."""
import logging
from functools import partial, reduce

from coach import create_coach, run_window, set_exploration
from configuration import LAKE
from directions import MOVES
from mission import create_world
from rovers import count_states
from settings import Rovers
from tabular import freeze
from training import (
    LOG_FORMAT, Coach, Counts, Learner, Method, Record, Sample,
)
from values import Table


def create_table(lake: Rovers) -> Table:
    return dict.fromkeys(range(count_states(lake)), (0.0,) * len(MOVES))


def get_block(lake: Rovers, start: int) -> range:
    return range(start, min(start + lake.interval, lake.windows))


def add_sample(coach: Coach, record: Record, window: int) -> Record:
    """Freeze the policy and start new counts."""
    table, world, counts = record.learner
    chance = set_exploration(coach, window).chance
    sample = Sample(window, chance, counts, freeze(table))
    learner = Learner(table, world, Counts())
    return Record(learner, record.samples + (sample,))


def run_block(coach: Coach, record: Record, start: int) -> Record:
    block = get_block(coach.mission.lake, start)
    learner = reduce(partial(run_window, coach), block, record.learner)
    result = add_sample(coach, Record(learner, record.samples), block.stop)
    log_progress(result.samples[-1])
    return result


def log_progress(sample: Sample) -> None:
    """Show rewards and collisions, since a full run takes minutes."""
    logging.getLogger(__name__).info(
        "window %d, exploration %.2f, %s",
        sample.window, sample.chance, sample.counts,
    )


def create_record(coach: Coach) -> Record:
    mission = coach.mission
    table = create_table(mission.lake)
    learner = Learner(table, create_world(mission), Counts())
    return add_sample(coach, Record(learner, ()), 0)


def learn_rovers(lake: Rovers, method: Method) -> Record:
    coach = create_coach(lake, method)
    starts = range(0, lake.windows, lake.interval)
    return reduce(partial(run_block, coach), starts, create_record(coach))


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format=LOG_FORMAT)
    learn_rovers(LAKE, Method.EXPECTED)

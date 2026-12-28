"""Turn the totals of a training into the points of its curves."""
from functools import partial
from itertools import pairwise, starmap
from math import nan

from charts import RUNS_PER_POINT, Rate, Rates
from training import History, Tally


def calculate_loss_mean(before: Tally, after: Tally) -> float:
    """Before the first update there is no loss."""
    updates = after.updates - before.updates
    return (after.loss - before.loss) / updates if updates else nan


def create_rate(length: int, before: Tally, after: Tally) -> Rate:
    """The length of a full run turns the totals into means per run."""
    share = length / (after.steps - before.steps)
    rewards = (after.rewards - before.rewards) * share
    deliveries = (after.deliveries - before.deliveries) * share
    loss = calculate_loss_mean(before, after)
    return Rate(after.steps, after.collisions, rewards, deliveries, loss)


def list_rates(history: History) -> Rates:
    """The last point can cover fewer runs, so the totals are exact."""
    _, first, *_ = history
    points = *history[:-1:RUNS_PER_POINT], history[-1]
    create = partial(create_rate, first.steps)
    return tuple(starmap(create, pairwise(points)))

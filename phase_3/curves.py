"""Turn the totals of a training into the points of its curves."""
from itertools import pairwise, starmap
from math import nan

from charts import RUNS_PER_POINT, STEP_UNIT, Rate, Rates
from training import History, Tally


def calculate_loss_mean(before: Tally, after: Tally) -> float:
    """Before the first update there is no loss."""
    updates = after.updates - before.updates
    return (after.loss - before.loss) / updates if updates else nan


def create_rate(before: Tally, after: Tally) -> Rate:
    share = STEP_UNIT / (after.steps - before.steps)
    deliveries = (after.deliveries - before.deliveries) * share
    loss = calculate_loss_mean(before, after)
    return Rate(after.steps, after.collisions, deliveries, loss)


def list_rates(history: History) -> Rates:
    """The last point can cover fewer runs, so the totals are exact."""
    points = *history[:-1:RUNS_PER_POINT], history[-1]
    return tuple(starmap(create_rate, pairwise(points)))

"""Count how often each rover type enters the lake in a test."""
from functools import partial, reduce

from chart_data import Usage
from rover_eval import list_cases
from settings import Evaluation, Rovers
from simulate import simulate
from survey import Activity
from tallies import add_counts
from values import Policy
from verdict import list_activity


def count_entries(row: Activity) -> Usage:
    """Count both directions. Staying in the lake is not an entry."""
    dry = row.out_dry + row.back_dry
    return Usage(dry, row.out_flooded + row.back_flooded)


def measure_usage(
    lake: Rovers, tests: Evaluation, policy: Policy
) -> tuple[Usage, ...]:
    run = partial(simulate, lake, policy)
    surveys = map(run, list_cases(tests, lake.flip))
    groups = zip(*map(list_activity, surveys))
    return tuple(count_entries(reduce(add_counts, rows)) for rows in groups)

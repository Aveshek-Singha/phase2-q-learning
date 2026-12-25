"""Share short test runs of the scripted policies."""
from functools import lru_cache

from simulate import simulate
from survey import Activity, Case, Survey
from tests.constants import FLEET
from values import Policy
from verdict import list_activity

DRY_START = Case(seed=503, is_flooded=False, flip=0.5, ticks=400)
FLOODED_START = DRY_START._replace(is_flooded=True)
# One rover of each type leaves at once and the lake never flips.
PAIR = FLEET._replace(per_type=1, delay_choices=1)
STILL = Case(seed=503, is_flooded=False, flip=0.0, ticks=8)
TRIP = Activity(out_dry=1, back_dry=1, crossings=1, distance=8)


@lru_cache(maxsize=16)
def run_case(policy: Policy, case: Case) -> Survey:
    return simulate(FLEET, policy, case)


def list_crossings(survey: Survey) -> tuple[int, ...]:
    return tuple(row.crossings for row in list_activity(survey))


def list_trips(survey: Survey) -> tuple[int, ...]:
    rows = list_activity(survey)
    return tuple(row.crossings + row.detours for row in rows)

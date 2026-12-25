"""Share short test runs of the scripted policies."""
from functools import lru_cache

from fleet import Kind
from simulate import simulate, sum_activity
from survey import Activity, Case, Survey
from tests.constants import FLEET
from values import Policy

DRY_START = Case(seed=503, is_flooded=False, flip=0.5, ticks=400)
FLOODED_START = DRY_START._replace(is_flooded=True)
# One rover of each type leaves at once and the lake never flips.
PAIR = FLEET._replace(per_type=1, delay_choices=1)
STILL = Case(seed=503, is_flooded=False, flip=0.0, ticks=8)


@lru_cache(maxsize=16)
def run_case(policy: Policy, case: Case) -> Survey:
    return simulate(FLEET, policy, case)


def list_activity(survey: Survey) -> tuple[Activity, ...]:
    return tuple(sum_activity(survey, kind) for kind in Kind)


def list_crossings(survey: Survey) -> tuple[int, ...]:
    return tuple(row.crossings for row in list_activity(survey))


def list_trips(survey: Survey) -> tuple[int, ...]:
    rows = list_activity(survey)
    return tuple(row.crossings + row.detours for row in rows)


def count_wrong(survey: Survey) -> tuple[int, int]:
    """Count Type A in a flooded lake and Type B in a dry one."""
    west, north = list_activity(survey)
    flooded = west.out_flooded + west.back_flooded + west.stay_flooded
    dry = north.out_dry + north.back_dry + north.stay_dry
    return flooded, dry


def get_harm(survey: Survey) -> tuple[int, int]:
    return survey.counts.collisions, survey.counts.soaked

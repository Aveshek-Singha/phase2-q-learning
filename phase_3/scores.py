"""Test a policy with every case and count the results."""
from functools import partial
from itertools import compress
from random import Random

from exam import (
    LEGS, MEASURED, SEEDS, Cases, Outcome, Outcomes, Policy, Score, Trips,
)
from rules import MAX_MOVES
from shuttle import Place
from trials import run_case


def list_passed(trips: Trips) -> Trips:
    """A trip that finished both legs had no collision."""
    return tuple(trip for trip in trips if trip.legs == LEGS)


def create_score(trips: Trips) -> Score:
    passed = list_passed(trips)
    quick = sum(trip.moves < MAX_MOVES for trip in passed)
    shared = sum(trip.steps <= MAX_MOVES for trip in passed)
    collided = sum(trip.collisions > 0 for trip in trips)
    late = len(trips) - len(passed) - collided
    return Score(len(trips), len(passed), quick, shared, collided, late)


def select_trips(cases: Cases, trips: Trips, place: Place) -> Trips:
    """Pick the trips on which the measured courier starts there."""
    matches = (case.places[MEASURED] is place for case in cases)
    return tuple(compress(trips, matches))


def run_cases(policy: Policy, cases: Cases, seed: int) -> Trips:
    run = partial(run_case, policy, Random(seed))
    return tuple(map(run, cases))


def examine_seed(policy: Policy, cases: Cases, seed: int) -> Outcomes:
    trips = run_cases(policy, cases, seed)
    return tuple(
        Outcome(seed, place, create_score(select_trips(cases, trips, place)))
        for place in Place
    )


def examine(policy: Policy, cases: Cases) -> Outcomes:
    """Repeat all cases with the turn orders of every seed."""
    groups = (examine_seed(policy, cases, seed) for seed in SEEDS)
    return tuple(outcome for group in groups for outcome in group)

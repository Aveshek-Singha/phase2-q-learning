"""Choose the learning method and discount by fixed rules.

The candidate that passes with the most seeds wins. More trips decide
a tie, then more passing policies during training. If all are equal,
the first in the list wins. Sampled updates come first because they do
not need the flip chance. Discounts keep their order in the settings.

The winner must pass with every seed. Otherwise there is no choice.
"""
from functools import partial
from itertools import product

from settings import Experiment
from study import (
    Candidate, Candidates, ComparisonError, Job, JobResults, Jobs, Rank,
)
from training import Method


def list_candidates(study: Experiment) -> Candidates:
    pairs = product(Method, study.gammas)
    return tuple(Candidate(*pair) for pair in pairs)


def list_jobs(study: Experiment) -> Jobs:
    """Train every candidate with the same seeds."""
    pairs = product(list_candidates(study), study.seeds)
    return tuple(Job(*pair, study.screen_windows) for pair in pairs)


def rank_candidate(results: JobResults, candidate: Candidate) -> Rank:
    rows = tuple(row for row in results if row.job.candidate == candidate)
    seeds = sum(row.is_passed for row in rows)
    trips = sum(row.trips for row in rows)
    return Rank(seeds, trips, sum(row.passed_checks for row in rows))


def check_jobs(study: Experiment, results: JobResults) -> None:
    """Never choose from missing, repeated or foreign runs."""
    jobs = sorted(row.job for row in results)
    if jobs == sorted(list_jobs(study)):
        return
    raise ComparisonError("The results do not match the planned runs")


def select_candidate(study: Experiment, results: JobResults) -> Candidate:
    check_jobs(study, results)
    rank = partial(rank_candidate, results)
    best = max(list_candidates(study), key=rank)
    if rank(best).passed_seeds == len(study.seeds):
        return best
    raise ComparisonError("No candidate passed with every seed")

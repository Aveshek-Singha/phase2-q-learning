"""List the training runs of the comparison."""
from itertools import product

from settings import Experiment, Settings
from study import Candidate, Candidates, Job, Jobs
from training import Method


def list_candidates(study: Experiment) -> Candidates:
    pairs = product(Method, study.gammas)
    return tuple(Candidate(*pair) for pair in pairs)


def list_jobs(study: Experiment) -> Jobs:
    """Train every candidate with the same seeds."""
    pairs = product(list_candidates(study), study.seeds)
    return tuple(Job(*pair, study.screen_windows) for pair in pairs)


def list_final_jobs(settings: Settings, candidate: Candidate) -> Jobs:
    """Train with new seeds, once briefly and once at full length."""
    _, lake, _, study = settings
    lengths = study.screen_windows, lake.windows
    pairs = product(lengths, study.confirm_seeds)
    return tuple(Job(candidate, seed, windows) for windows, seed in pairs)

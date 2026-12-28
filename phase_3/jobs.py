"""Train and test one discount and rank the results."""
from functools import partial
from itertools import product, starmap

from evaluate_couriers import evaluate_couriers
from evidence import round_seconds
from exam import Cases, Exam, Score
from settings import Settings
from study import (
    GAMMAS, TRAINING_SEEDS, ComparisonError, Job, JobRow, JobRows, Jobs, Rank,
)
from verdict import has_reached, list_scores


def list_jobs() -> Jobs:
    return tuple(starmap(Job, product(GAMMAS, TRAINING_SEEDS)))


def configure(settings: Settings, job: Job) -> Settings:
    """Only the discount and the seed differ from the final run."""
    learning = settings.learning._replace(gamma=job.gamma, seed=job.seed)
    return settings._replace(learning=learning)


def get_passed(score: Score) -> int:
    return score.passed


def create_row(job: Job, exam: Exam) -> JobRow:
    total = exam.history[-1]
    used = total.steps, total.collisions, total.deliveries
    score = min(list_scores(exam), key=get_passed)
    result = score.cases, score.passed, score.collided, score.late
    return JobRow(*job, *used, round_seconds(exam), *result)


def run_job(settings: Settings, cases: Cases, job: Job) -> JobRow:
    return create_row(job, evaluate_couriers(configure(settings, job), cases))


def select_rows(rows: JobRows, gamma: float) -> JobRows:
    return tuple(row for row in rows if row.gamma == gamma)


def create_rank(rows: JobRows, gamma: float) -> Rank:
    """The weakest seed decides. Fewer collisions settle a tie."""
    own = select_rows(rows, gamma)
    collisions = sum(row.training_collisions for row in own)
    return Rank(min(row.passed for row in own), -collisions)


def is_reliable(rows: JobRows, gamma: float) -> bool:
    """Every seed must reach the target of the assignment."""
    own = select_rows(rows, gamma)
    return all(has_reached(row.passed, row.cases) for row in own)


def select_gamma(rows: JobRows) -> float:
    best = max(GAMMAS, key=partial(create_rank, rows))
    if is_reliable(rows, best):
        return best
    raise ComparisonError("No discount reached the target with every seed")

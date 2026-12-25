"""Train one candidate and test every policy that the run saved."""
from exam import Exam
from rover_eval import examine
from settings import Evaluation, Rovers
from study import Job, JobResult
from train_rovers import learn_rovers
from verdict import count_crossings, has_passed


def configure_lake(lake: Rovers, job: Job) -> Rovers:
    """Only the compared settings differ from the main run."""
    gamma = job.candidate.gamma
    return lake._replace(gamma=gamma, seed=job.seed, windows=job.windows)


def create_short_tests(tests: Evaluation) -> Evaluation:
    """Keep the seeds of the final test unseen while choosing."""
    seeds, ticks = (tests.progress_seed,), tests.progress_ticks
    return tests._replace(seeds=seeds, ticks=ticks, diagnostics=())


def count_trips(exam: Exam) -> int:
    """Take the run with the fewest crossings."""
    return min(count_crossings(score) for _, score in exam.outcomes)


def create_result(
    job: Job, exams: tuple[Exam, ...], min_trips: int
) -> JobResult:
    checks = tuple(has_passed(exam, min_trips) for exam in exams)
    trips = count_trips(exams[-1]) if checks[-1] else 0
    return JobResult(job, checks[-1], trips, sum(checks))


def run_job(lake: Rovers, tests: Evaluation, job: Job) -> JobResult:
    settings, short = configure_lake(lake, job), create_short_tests(tests)
    record = learn_rovers(settings, job.candidate.method)
    policies = (sample.policy for sample in record.samples)
    exams = tuple(examine(settings, short, policy) for policy in policies)
    return create_result(job, exams, tests.min_trips)

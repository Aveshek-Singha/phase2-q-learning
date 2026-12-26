"""Train one candidate and test what it learned."""
from exam import Exam
from rover_eval import examine
from settings import Evaluation, Rovers
from study import Faults, Job, JobResult
from train_rovers import learn_rovers
from training import Record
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


def count_faults(exam: Exam) -> Faults:
    wrong = sum(len(proof.wrong) for proof in exam.proofs)
    stuck = sum(len(proof.stuck) for proof in exam.proofs)
    rows = tuple(
        (row.collisions, row.detours, row.extra) for _, row in exam.outcomes
    )
    return Faults(wrong, stuck, *map(sum, zip(*rows)))


def create_result(
    job: Job, exams: tuple[Exam, ...], min_trips: int
) -> JobResult:
    checks = tuple(has_passed(exam, min_trips) for exam in exams)
    last, is_passed = exams[-1], checks[-1]
    trips = count_trips(last) if is_passed else 0
    return JobResult(job, is_passed, trips, sum(checks), count_faults(last))


def train_job(lake: Rovers, job: Job) -> Record:
    return learn_rovers(configure_lake(lake, job), job.candidate.method)


def run_job(lake: Rovers, tests: Evaluation, job: Job) -> JobResult:
    """Give the short test to every policy that the run saved."""
    short, record = create_short_tests(tests), train_job(lake, job)
    policies = (sample.policy for sample in record.samples)
    exams = tuple(examine(lake, short, policy) for policy in policies)
    return create_result(job, exams, tests.min_trips)


def confirm_job(lake: Rovers, tests: Evaluation, job: Job) -> JobResult:
    """Give the final test to the last policy only."""
    policy = train_job(lake, job).samples[-1].policy
    exam = examine(lake, tests._replace(diagnostics=()), policy)
    return create_result(job, (exam,), tests.min_trips)

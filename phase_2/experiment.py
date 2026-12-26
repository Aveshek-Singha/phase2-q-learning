"""Compare the learning settings, then confirm the best with new seeds.

Running this file trains every candidate and takes a long time. It
saves the settings and both tables in a new folder.
"""
import logging
from concurrent.futures import ProcessPoolExecutor
from functools import partial
from pathlib import Path

from artifacts import StudyFile
from compare import select_candidate
from configuration import load_settings
from evidence import get_run_folder
from files import write_json
from job_table import describe_result, save_results
from jobs import confirm_job, run_job
from schedule import list_final_jobs, list_jobs
from settings import CONFIG, Settings
from study import WORKERS, Candidate, JobResult, JobResults, Jobs, Work
from training import LOG_FORMAT


def log_result(result: JobResult) -> JobResult:
    logging.getLogger(__name__).info("%s", describe_result(result))
    return result


def run_jobs(work: Work, jobs: Jobs) -> JobResults:
    """Train several jobs at once and keep their order."""
    with ProcessPoolExecutor(WORKERS) as pool:
        return tuple(map(log_result, pool.map(work, jobs)))


def create_folder(settings: Settings, folder: Path) -> None:
    """Refuse an existing folder, so no result is ever replaced."""
    folder.mkdir(parents=True)
    sections = (section._asdict() for section in settings)
    path = folder / StudyFile.SETTINGS
    write_json(path, dict(zip(Settings._fields, sections)))
    logging.getLogger(__name__).info("Results go to %s", folder)


def compare_candidates(settings: Settings, folder: Path) -> Candidate:
    """Save every result, also when no candidate is good enough."""
    _, lake, tests, study = settings
    results = run_jobs(partial(run_job, lake, tests), list_jobs(study))
    save_results(folder / StudyFile.COMPARISON, results)
    return select_candidate(study, results)


def confirm_candidate(
    settings: Settings, folder: Path, candidate: Candidate
) -> JobResults:
    work = partial(confirm_job, settings.rovers, settings.evaluation)
    results = run_jobs(work, list_final_jobs(settings, candidate))
    save_results(folder / StudyFile.CONFIRMATION, results)
    return results


def run_experiment(settings: Settings, folder: Path) -> JobResults:
    create_folder(settings, folder)
    best = compare_candidates(settings, folder)
    logging.getLogger(__name__).info("Chosen: %s with gamma %s", *best)
    return confirm_candidate(settings, folder, best)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format=LOG_FORMAT)
    run_experiment(load_settings(CONFIG), get_run_folder())

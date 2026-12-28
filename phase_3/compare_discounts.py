"""Compare two discounts with three training seeds each.

Running this file trains six times, two at once, and saves the results
in a new folder. The better discount goes into config.json by hand. The
command fails if no discount reaches the target with every seed.
"""
import logging
from concurrent.futures import ProcessPoolExecutor
from functools import partial
from pathlib import Path

from torch import set_num_threads

from artifacts import Artifact
from cases import list_cases
from configuration import SETTINGS
from evidence import create_folder, get_run_folder
from exam import Cases
from files import write_table
from jobs import list_jobs, run_job, select_gamma
from settings import Settings
from study import WORKERS, JobRow, JobRows
from training import LOG_FORMAT, THREADS

LOGGER = logging.getLogger(__name__)


def log_row(row: JobRow) -> JobRow:
    LOGGER.info("%s", row)
    return row


def create_pool() -> ProcessPoolExecutor:
    """Every process uses as many threads as the final run."""
    return ProcessPoolExecutor(
        WORKERS, initializer=set_num_threads, initargs=(THREADS,)
    )


def run_jobs(settings: Settings, cases: Cases) -> JobRows:
    work = partial(run_job, settings, cases)
    with create_pool() as pool:
        return tuple(map(log_row, pool.map(work, list_jobs())))


def compare_discounts(settings: Settings, cases: Cases, folder: Path) -> None:
    create_folder(settings, folder)
    rows = run_jobs(settings, cases)
    write_table(folder / Artifact.COMPARISON, rows)
    LOGGER.info("Chosen discount: %s", select_gamma(rows))


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format=LOG_FORMAT)
    compare_discounts(SETTINGS, list_cases(), get_run_folder())

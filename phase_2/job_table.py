"""Save the results of training runs as a table and load them."""
import csv
import logging
from pathlib import Path

from files import write_table
from study import (
    Candidate, ComparisonError, Faults, Job, JobResult, JobResults, JobRow,
)
from training import Method

# How the table writes a yes or no value.
FLAGS = {"True": True, "False": False}


def create_row(result: JobResult) -> JobRow:
    job, is_passed, trips, checks, faults = result
    return JobRow(
        *job.candidate, job.seed, job.windows, is_passed, trips, checks,
        *faults,
    )


def describe_result(result: JobResult) -> str:
    """Name every value, as the columns of the table do."""
    pairs = create_row(result)._asdict().items()
    return ", ".join(f"{name} {value}" for name, value in pairs)


def save_results(path: Path, results: JobResults) -> None:
    write_table(path, tuple(map(create_row, results)))


def parse_row(line: list[str]) -> JobResult:
    method, gamma, seed, windows, flag, trips, checks, *faults = line
    candidate = Candidate(Method(method), float(gamma))
    job = Job(candidate, int(seed), int(windows))
    outcome = FLAGS[flag], int(trips), int(checks)
    return JobResult(job, *outcome, Faults._make(map(int, faults)))


def read_lines(path: Path) -> list[list[str]]:
    with path.open(newline="", encoding="utf8") as stream:
        header, *lines = csv.reader(stream)
    if tuple(header) == JobRow._fields:
        return lines
    raise ComparisonError("Unexpected columns")


def load_results(path: Path) -> JobResults:
    try:
        return tuple(map(parse_row, read_lines(path)))
    except (OSError, ValueError, KeyError, TypeError) as error:
        logging.getLogger(__name__).error("Table error: %s", error)
        raise ComparisonError(f"Invalid table: {error}") from error

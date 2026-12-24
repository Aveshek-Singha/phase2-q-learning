"""Save the tables, settings and charts of one training run."""
from pathlib import Path
from uuid import uuid4

import numpy as np

from artifacts import OUTPUTS, PATH_SEPARATOR, Artifact, Report, TripRow
from files import save_figure, write_json, write_table
from journey import Progress, Trip
from learning_plots import draw_learning
from route_plots import draw_routes
from train_transport import learn_transport
from transport import is_delivered
from transport_eval import (
    count_steps, measure_trip, select_distinct, summarize,
)
from values import Table


def save_report(folder: Path, run: Progress) -> Report:
    """Refuse an existing folder, so no result is ever replaced."""
    folder.mkdir(parents=True)
    save_tables(folder, run)
    save_charts(folder, run)
    return save_summary(folder / Artifact.SUMMARY, create_report(run))


def create_report(run: Progress) -> Report:
    final = run.checks[-1]
    board = final.trips[0].layout.board
    distinct = summarize(select_distinct(final))
    return Report(board, summarize(final), distinct)


def save_tables(folder: Path, run: Progress) -> None:
    checks = tuple(summarize(check) for check in run.checks)
    write_table(folder / Artifact.EPISODES, list_rows(run.trips))
    write_table(folder / Artifact.CASES, list_rows(run.checks[-1].trips))
    write_table(folder / Artifact.CHECKS, checks)
    save_q_table(folder / Artifact.Q_TABLE, run.table)


def list_rows(trips: tuple[Trip, ...]) -> tuple[TripRow, ...]:
    return tuple(describe(*numbered) for numbered in enumerate(trips, 1))


def describe(number: int, trip: Trip) -> TripRow:
    _, item, start = trip.layout
    cells = PATH_SEPARATOR.join(map(str, trip.path.cells))
    return TripRow(
        number, start, item, count_steps(trip), measure_trip(trip),
        trip.path.reward, trip.path.pickup, is_delivered(*trip), cells,
    )


def save_q_table(path: Path, table: Table) -> None:
    rows = [table[index] for index in range(len(table))]
    np.save(path, np.array(rows))


def save_summary(path: Path, report: Report) -> Report:
    summaries = (report.all_cases._asdict(), report.distinct_cells._asdict())
    values = (report.board._asdict(), *summaries)
    write_json(path, dict(zip(Report._fields, values)))
    return report


def save_charts(folder: Path, run: Progress) -> None:
    save_figure(folder / Artifact.LEARNING, draw_learning(run))
    save_figure(folder / Artifact.ROUTES, draw_routes(run))


def get_run_folder() -> Path:
    return OUTPUTS / uuid4().hex


if __name__ == "__main__":
    print(save_report(get_run_folder(), learn_transport()))

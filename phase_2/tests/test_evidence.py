"""Check that saved evidence matches the training run it came from."""
import csv
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

import numpy as np

from artifacts import Artifact, Report
from evidence import describe, get_run_folder, save_charts, save_report
from journey import Layout, Trip
from tests.constants import DOWN_RIGHT, GRID, SMALL, UP
from tests.layouts import travel
from tests.runs import train_once

RUN = train_once(SMALL)


def read_rows(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf8", newline="") as stream:
        return list(csv.DictReader(stream))


class SavedRun(TestCase):
    folder: Path
    report: Report

    @classmethod
    def setUpClass(cls) -> None:
        temporary = TemporaryDirectory()
        cls.addClassCleanup(temporary.cleanup)
        cls.folder = Path(temporary.name) / "nested" / "run"
        cls.report = save_report(cls.folder, RUN)

    def test_every_artifact_is_saved(self) -> None:
        names = {path.name for path in self.folder.iterdir()}
        self.assertEqual(names, set(Artifact))

    def test_existing_folder_is_never_overwritten(self) -> None:
        with self.assertRaises(FileExistsError):
            save_report(self.folder, RUN)

    def test_episode_table_logs_every_reward(self) -> None:
        rows = read_rows(self.folder / Artifact.EPISODES)
        rewards = [str(trip.path.reward) for trip in RUN.trips]
        self.assertEqual([row["reward"] for row in rows], rewards)
        self.assertEqual(rows[0]["number"], "1")

    def test_case_table_holds_the_last_check(self) -> None:
        rows = read_rows(self.folder / Artifact.CASES)
        delivered = sum(row["is_delivered"] == str(True) for row in rows)
        self.assertEqual(len(rows), SMALL.size ** 4)
        self.assertEqual(delivered, self.report.all_cases.delivered)

    def test_check_table_has_every_checkpoint(self) -> None:
        rows = read_rows(self.folder / Artifact.CHECKS)
        episodes = [row["episodes"] for row in rows]
        self.assertEqual(episodes, ["0", "25", "50", "60"])

    def test_summary_records_the_settings(self) -> None:
        data = json.loads((self.folder / Artifact.SUMMARY).read_bytes())
        self.assertEqual(data["board"], SMALL._asdict())
        saved = data["distinct_cells"]
        self.assertEqual(saved, self.report.distinct_cells._asdict())

    def test_distinct_summary_leaves_out_overlaps(self) -> None:
        self.assertEqual(self.report.all_cases.cases, 9 * 9)
        self.assertEqual(self.report.distinct_cells.cases, 8 * 7)
        self.assertEqual(self.report.distinct_cells.episodes, SMALL.episodes)

    def test_saved_q_table_matches_training(self) -> None:
        rows = np.load(self.folder / Artifact.Q_TABLE).tolist()
        self.assertEqual(rows, [list(RUN.table[index]) for index in RUN.table])


class Charts(TestCase):
    def test_each_chart_goes_to_its_own_file(self) -> None:
        with patch("evidence.save_figure") as save:
            save_charts(Path(), RUN)
        calls = (call.args for call in save.call_args_list)
        titles = {path.name: chart.get_suptitle() for path, chart in calls}
        self.assertIn("progress", titles[Artifact.LEARNING])
        self.assertIn("trip", titles[Artifact.ROUTES])


class Rows(TestCase):
    def test_row_describes_one_trip(self) -> None:
        layout = Layout(GRID, 12, 6)
        path = travel(layout, (UP, UP) + (DOWN_RIGHT,) * 2)
        row = describe(7, Trip(layout, path))
        self.assertEqual(row[:4], (7, 6, 12, 4))
        self.assertEqual(row[4:], (3, -4, None, False, "6 1 1 7 13"))

    def test_run_folders_are_new_each_time(self) -> None:
        self.assertFalse(get_run_folder() == get_run_folder())

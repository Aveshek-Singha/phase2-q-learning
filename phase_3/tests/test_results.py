"""Check that the recorded results belong to the current settings."""
import json
from unittest import TestCase

from artifacts import Artifact
from configuration import SETTINGS, load_settings
from jobs import list_jobs, select_gamma
from rules import MAX_COLLISIONS, MAX_SECONDS, MAX_STEPS, ROOT
from study import Job, JobRow
from tests.folders import read_table
from verdict import has_reached

COMPARISON = ROOT / "results" / "comparison"
FINAL = ROOT / "results" / "final"
ROWS = tuple(
    JobRow._make(map(float, row.values()))
    for row in read_table(COMPARISON / Artifact.COMPARISON)
)


class Comparison(TestCase):
    def test_every_job_has_a_row(self) -> None:
        jobs = tuple(Job(row.gamma, row.seed) for row in ROWS)
        self.assertEqual(jobs, list_jobs())

    def test_settings_use_the_better_discount(self) -> None:
        self.assertEqual(SETTINGS.learning.gamma, select_gamma(ROWS))

    def test_only_the_discount_changed_afterwards(self) -> None:
        before = load_settings(COMPARISON / Artifact.SETTINGS)
        gamma = SETTINGS.learning.gamma
        learning = before.learning._replace(gamma=gamma)
        self.assertEqual(before._replace(learning=learning), SETTINGS)


class Final(TestCase):
    def test_run_used_the_current_settings(self) -> None:
        saved = load_settings(FINAL / Artifact.SETTINGS)
        self.assertEqual(saved, SETTINGS)

    def test_every_score_reaches_the_target(self) -> None:
        rows = read_table(FINAL / Artifact.SCORES)
        self.assertEqual(len(rows), 6)
        for row in rows:
            self.assertTrue(has_reached(int(row["passed"]), int(row["cases"])))

    def test_training_stayed_below_its_limits(self) -> None:
        *_, last = read_table(FINAL / Artifact.TRAINING)
        summary = json.loads((FINAL / Artifact.SUMMARY).read_text("utf8"))
        self.assertTrue(summary["is_passed"])
        self.assertLess(summary["seconds"], MAX_SECONDS)
        self.assertLess(int(last["steps"]), MAX_STEPS)
        self.assertLess(int(last["collisions"]), MAX_COLLISIONS)

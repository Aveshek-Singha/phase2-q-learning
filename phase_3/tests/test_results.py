"""Check that the recorded results belong to the current settings."""
import json
from unittest import TestCase

from artifacts import COMPARISON_RUN, FINAL_RUN, Artifact, ScoreRow
from configuration import SETTINGS, load_settings
from exam import SEEDS
from files import read_table
from jobs import list_jobs, select_gamma
from rules import MAX_COLLISIONS, MAX_SECONDS, MAX_STEPS, SHARE_LEVELS
from study import Job, JobRow
from shuttle import Place
from tests.team_cases import FOCAL_CASES, OLD_DISCOUNT, OLD_STEPS
from training import Tally
from verdict import has_reached

ROWS = read_table(COMPARISON_RUN / Artifact.COMPARISON, JobRow)


class Comparison(TestCase):
    def test_every_job_has_a_row(self) -> None:
        jobs = tuple(Job(row.gamma, row.seed) for row in ROWS)
        self.assertEqual(jobs, list_jobs())

    def test_settings_use_the_better_discount(self) -> None:
        self.assertEqual(SETTINGS.learning.gamma, select_gamma(ROWS))

    def test_historical_discount_comparison_settings(self) -> None:
        before = load_settings(COMPARISON_RUN / Artifact.SETTINGS)
        self.assertEqual(before.rewards.blocked, 0)
        self.assertEqual(before.training.steps, OLD_STEPS)
        self.assertEqual(before.learning.gamma, OLD_DISCOUNT)


class Final(TestCase):
    def test_run_used_the_current_settings(self) -> None:
        saved = load_settings(FINAL_RUN / Artifact.SETTINGS)
        self.assertEqual(saved, SETTINGS)

    def test_every_score_reaches_the_target(self) -> None:
        rows = read_table(FINAL_RUN / Artifact.SCORES, ScoreRow)
        self.assertEqual(len(rows), len(SEEDS) * len(Place))
        for row in rows:
            self.assertTrue(has_reached(row.passed, row.cases))

    def test_recorded_fast_returns_exceed_top_threshold(self) -> None:
        rows = read_table(FINAL_RUN / Artifact.SCORES, ScoreRow)
        for row in rows:
            self.assertEqual(row.cases, FOCAL_CASES)
            self.assertGreater(row.quick / row.cases, max(SHARE_LEVELS))
            self.assertLessEqual(row.quick, row.passed)

    def test_summary_shows_a_pass_in_time(self) -> None:
        text = (FINAL_RUN / Artifact.SUMMARY).read_text("utf8")
        summary = json.loads(text)
        self.assertTrue(summary["is_passed"])
        self.assertLess(summary["seconds"], MAX_SECONDS)

    def test_training_stayed_below_its_limits(self) -> None:
        *_, last = read_table(FINAL_RUN / Artifact.TRAINING, Tally)
        self.assertLess(last.steps, MAX_STEPS)
        self.assertLess(last.collisions, MAX_COLLISIONS)

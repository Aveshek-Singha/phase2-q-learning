"""Check the settings of the comparison and their separate seeds."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from configuration import CONFIG, load_settings, parse
from settings import (
    STUDY_KEY, ConfigurationError, Experiment, Json, Settings,
)
from study_checks import check_study


def write_config(folder: Path, key: str, value: Json) -> Path:
    """Save the settings with one changed value of the study."""
    data: dict[str, dict[str, Json]] = json.loads(CONFIG.read_bytes())
    study = data[STUDY_KEY] | {key: value}
    path = folder / CONFIG.name
    path.write_text(json.dumps(data | {STUDY_KEY: study}), encoding="utf8")
    return path


class Study(TestCase):
    def assert_rejected(self, data: Settings, reason: str) -> None:
        with self.assertRaisesRegex(ConfigurationError, reason):
            check_study(data)

    def assert_study_rejected(self, study: Experiment, reason: str) -> None:
        data = parse(CONFIG)
        self.assert_rejected(data._replace(experiment=study), reason)

    def test_every_list_needs_a_value(self) -> None:
        study = parse(CONFIG).experiment
        self.assert_study_rejected(study._replace(gammas=()), "trials")
        self.assert_study_rejected(study._replace(seeds=()), "trials")
        self.assert_study_rejected(study._replace(confirm_seeds=()), "trials")

    def test_final_test_needs_a_seed(self) -> None:
        data = parse(CONFIG)
        tests = data.evaluation._replace(seeds=())
        self.assert_rejected(data._replace(evaluation=tests), "trials")

    def test_repeated_discount_rejected(self) -> None:
        study = parse(CONFIG).experiment._replace(gammas=(0.9, 0.9))
        self.assert_study_rejected(study, "repeated gamma")

    def test_confirming_repeats_no_seed(self) -> None:
        study = parse(CONFIG).experiment
        copy = study._replace(confirm_seeds=study.seeds[:1])
        self.assert_study_rejected(copy, "repeated seed")

    def test_test_seeds_are_never_used_for_training(self) -> None:
        data = parse(CONFIG)
        for seed in (*data.evaluation.seeds, data.evaluation.progress_seed):
            study = data.experiment._replace(seeds=(seed,))
            self.assert_study_rejected(study, "repeated seed")
            lake = data.rovers._replace(seed=seed)
            self.assert_rejected(data._replace(rovers=lake), "rover seed")

    def test_choosing_and_testing_use_different_seeds(self) -> None:
        data = parse(CONFIG)
        first, *_ = data.evaluation.seeds
        tests = data.evaluation._replace(progress_seed=first)
        self.assert_rejected(data._replace(evaluation=tests), "repeated seed")

    def test_loading_a_file_checks_the_study(self) -> None:
        with TemporaryDirectory() as folder:
            path = write_config(Path(folder), "confirm_seeds", [])
            with self.assertRaisesRegex(ConfigurationError, "trials"):
                load_settings(path)

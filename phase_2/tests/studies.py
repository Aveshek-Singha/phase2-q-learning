"""Share the settings of a small comparison between tests."""
from pathlib import Path

from artifacts import StudyFile
from fleet import Kind, Rover
from job_table import load_results
from proof import Proof, View
from settings import Evaluation, Experiment
from study import Candidate, JobResults
from tests.constants import EMPTY, FLEET
from training import Method

TESTS = Evaluation(
    seeds=(503, 509), ticks=900, progress_seed=307, progress_ticks=300,
    diagnostics=(0, 1), min_trips=2,
)
SHORT = Evaluation(
    seeds=(307,), ticks=300, progress_seed=307, progress_ticks=300,
    diagnostics=(), min_trips=2,
)
# The job must replace the discount, the seed and the length.
LESSON = FLEET._replace(
    window=50, windows=7, interval=150, decay=0.7, floor=0.02, alpha=0.1,
    gamma=0.5, seed=1,
)
STUDY = Experiment(
    gammas=(0.9, 0.95), seeds=(3, 5), confirm_seeds=(7,), screen_windows=40,
)
SAMPLED_LOW = Candidate(Method.SAMPLED, 0.9)
SAMPLED_HIGH = Candidate(Method.SAMPLED, 0.95)
EXPECTED_LOW = Candidate(Method.EXPECTED, 0.9)
EXPECTED_HIGH = Candidate(Method.EXPECTED, 0.95)
CANDIDATES = (SAMPLED_LOW, SAMPLED_HIGH, EXPECTED_LOW, EXPECTED_HIGH)
# A made-up exam result in which every fault count differs.
VIEW = View(Rover(Kind.TYPE_A, 10, EMPTY), is_flooded=False)
PROOFS = Proof(9, (VIEW,), (VIEW,) * 2), Proof(9, (VIEW,) * 4, (VIEW,))


def load_both(folder: Path) -> tuple[JobResults, JobResults]:
    first = load_results(folder / StudyFile.COMPARISON)
    return first, load_results(folder / StudyFile.CONFIRMATION)

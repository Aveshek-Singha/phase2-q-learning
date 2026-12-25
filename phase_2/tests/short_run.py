"""Share a very short training run between the chart tests."""
import csv
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from rover_evidence import report_rovers
from tests.policies import CAREFUL, CARELESS, IDLE
from tests.studies import LESSON
from training import Counts, Sample

BRIEF = LESSON._replace(windows=4, interval=2)
RUN = (
    Sample(0, 1.0, Counts(), IDLE),
    Sample(2, 0.6, Counts(reward=-50, collisions=4), CARELESS),
    Sample(4, 0.2, Counts(reward=80, collisions=1), CAREFUL),
)
EXAMPLE = "rover_evidence.configure_example"


@contextmanager
def create_report() -> Iterator[Path]:
    """Run the whole command with a much shorter training."""
    with TemporaryDirectory() as parent:
        folder = Path(parent) / "run"
        with patch(EXAMPLE, return_value=BRIEF):
            report_rovers(folder)
        yield folder


def read_table(path: Path) -> list[list[str]]:
    with path.open(newline="", encoding="utf8") as stream:
        return list(csv.reader(stream))

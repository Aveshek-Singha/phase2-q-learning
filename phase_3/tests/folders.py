"""Share a temporary folder and a reader for saved tables."""
import csv
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase


class FolderCase(TestCase):
    """The folder does not exist yet. Its parent goes after the test."""

    def setUp(self) -> None:
        parent = TemporaryDirectory()
        self.addCleanup(parent.cleanup)
        self.folder = Path(parent.name) / "run"


def read_table(path: Path) -> tuple[dict[str, str], ...]:
    with path.open(newline="", encoding="utf8") as stream:
        return tuple(csv.DictReader(stream))

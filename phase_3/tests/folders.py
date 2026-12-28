"""Share a temporary folder."""
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase


class FolderCase(TestCase):
    """The folder does not exist yet. Its parent goes after the test."""

    def setUp(self) -> None:
        parent = TemporaryDirectory()
        self.addCleanup(parent.cleanup)
        self.folder = Path(parent.name) / "run"

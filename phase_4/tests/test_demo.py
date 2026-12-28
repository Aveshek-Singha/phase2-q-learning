"""Check that the demo starts as a script and only then."""
import sys
from importlib import import_module
from subprocess import run
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from rules import ROOT


class Start(TestCase):
    def test_script_reads_its_options_in_any_folder(self) -> None:
        command = sys.executable, str(ROOT / "demo.py"), "--wrong"
        with TemporaryDirectory() as folder:
            result = run(command, cwd=folder, capture_output=True, text=True)
        self.assertIn("[--save]", result.stderr)
        self.assertIn("unrecognized arguments: --wrong", result.stderr)

    def test_import_starts_nothing(self) -> None:
        with patch("showcase.run_demo") as start:
            import_module("demo")
        start.assert_not_called()

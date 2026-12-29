"""Check that the demo starts as a script and only then."""
import os
import sys
from importlib import import_module
from subprocess import CompletedProcess, run
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from rules import DEMO_ENTRY, IMPORT_PATH, ROOT


class Start(TestCase):
    def test_script_reads_its_options_in_any_folder(self) -> None:
        command = sys.executable, str(ROOT / "demo.py"), "--wrong"
        with TemporaryDirectory() as folder:
            result = run(command, cwd=folder, capture_output=True, text=True)
        self.assertIn("[--save]", result.stderr)
        self.assertIn("unrecognized arguments: --wrong", result.stderr)

    def test_import_starts_nothing(self) -> None:
        with patch("subprocess.run") as start:
            import_module("demo")
        start.assert_not_called()


class Launcher(TestCase):
    def test_help_preserves_parent_paths(self) -> None:
        from demo import launch
        paths = tuple(sys.path), os.environ.get(IMPORT_PATH)
        self.assertEqual(launch(("--help",)), 0)
        self.assertEqual((tuple(sys.path), os.environ.get(IMPORT_PATH)), paths)

    def test_forward_arguments_and_failure(self) -> None:
        from demo import launch
        failure = CompletedProcess[bytes](("demo",), 1)
        with patch("demo.subprocess.run", return_value=failure) as child:
            self.assertEqual(launch(("--save",)), failure.returncode)
        expected = sys.executable, str(DEMO_ENTRY), "--save"
        self.assertEqual(child.call_args.args[0], expected)

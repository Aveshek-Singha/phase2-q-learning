"""Check discovery outcomes without running this suite recursively."""
import unittest
from io import StringIO
from unittest.mock import patch

from checks import run_suite


def run_fixture(tests: unittest.TestSuite) -> int:
    discovery = patch.object(
        unittest.TestLoader, "discover", return_value=tests
    )
    with discovery, patch("sys.stderr", StringIO()):
        return run_suite()


def pass_probe() -> None:
    pass


def fail_probe() -> None:
    raise AssertionError("Deliberate fixture failure")


class Runner(unittest.TestCase):
    def test_empty_suite_rejected(self) -> None:
        with self.assertRaises(RuntimeError):
            run_fixture(unittest.TestSuite())

    def test_failure_rejected(self) -> None:
        tests = unittest.TestSuite([unittest.FunctionTestCase(fail_probe)])
        with self.assertRaises(RuntimeError):
            run_fixture(tests)

    def test_returns_number_of_successful_tests(self) -> None:
        tests = unittest.TestSuite([unittest.FunctionTestCase(pass_probe)])
        self.assertEqual(run_fixture(tests), 1)

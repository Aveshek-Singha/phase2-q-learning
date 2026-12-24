"""Run the Phase 2 tests with the standard library."""

import unittest

from settings import TEST_DIRECTORY


def run_suite() -> int:
    tests = unittest.TestLoader().discover(str(TEST_DIRECTORY))
    result = unittest.TextTestRunner().run(tests)
    is_valid = all((result.testsRun, result.wasSuccessful()))
    if is_valid:
        return result.testsRun
    raise RuntimeError("Phase 2 tests failed or no tests ran")


if __name__ == "__main__":
    print(run_suite())

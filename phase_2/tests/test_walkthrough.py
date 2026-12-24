"""Check the code listing used by the notebook."""
from contextlib import redirect_stdout
from io import StringIO
from unittest import TestCase

from journey import Student
from tabular import greedy
from walkthrough import show_code


class Listing(TestCase):
    def test_parts_are_printed_in_order(self) -> None:
        with redirect_stdout(StringIO()) as output:
            show_code(greedy, Student)
        first, second = output.getvalue().split("\n\n")
        self.assertTrue(first.startswith("def greedy(row: Row) -> int:"))
        self.assertTrue(second.startswith("class Student(NamedTuple):"))

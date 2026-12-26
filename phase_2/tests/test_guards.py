"""Probe conditions that stand inside an expression."""
import ast
from unittest import TestCase

from tests.guards import inspect_conditions
from tests.limits import Code

CHOICES = ("[a for a in b if {}]", "a if {} else b")


def list_codes(code: str) -> tuple[Code, ...]:
    nodes = ast.walk(ast.parse(code))
    rows = (row for node in nodes for row in inspect_conditions("", node))
    return tuple(row.code for row in rows)


class Choices(TestCase):
    def test_combined_and_negative_conditions_are_found(self) -> None:
        for test in ("not a", "a and b", "a != b", "a not in b"):
            for code in CHOICES:
                self.assertEqual(list_codes(code.format(test)), (Code.GUARD,))

    def test_simple_conditions_pass(self) -> None:
        for code in CHOICES:
            self.assertEqual(list_codes(code.format("a == b")), (Code.OK,))

    def test_every_filter_is_checked(self) -> None:
        codes = list_codes("[a for a in b if a if not a]")
        self.assertEqual(codes, (Code.OK, Code.GUARD))

    def test_result_names_the_line_of_the_condition(self) -> None:
        node = ast.parse("[a for a in b\nif not a]")
        choice, = (row for row in ast.walk(node)
                   if isinstance(row, ast.comprehension))
        result, = inspect_conditions("probe", choice)
        self.assertEqual((result.filename, result.line), ("probe", 2))

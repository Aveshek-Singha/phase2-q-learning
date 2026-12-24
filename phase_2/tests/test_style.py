"""Probe the checker using source strings without executing them."""
from unittest import TestCase

from tests.limits import LINES, TEXT_WIDTH, WIDTH
from tests.style import scan


def violations(code: str) -> tuple[str, ...]:
    return tuple(row[-1] for row in scan("probe", code) if row[-1])


class Audit(TestCase):
    def test_typed_function_at_limit(self) -> None:
        code = "def f() -> None:\n" + "    pass\n" * (LINES - 1)
        self.assertEqual(violations(code), ())
        self.assertEqual(violations(code + "    pass"), ("def",))

    def test_lambda_requires_typed_replacement(self) -> None:
        for code in ("lambda: None", "lambda value: value"):
            self.assertEqual(violations(code), ("def",))

    def test_keyword_only_parameter_counts(self) -> None:
        code = "def f(a: int, b: int, /, c: int, *, d: int) -> None: pass"
        self.assertEqual(violations(code), ("def",))

    def test_missing_return_annotation(self) -> None:
        self.assertEqual(violations("def f(): pass"), ("def",))

    def test_invalid_guards(self) -> None:
        for condition in ("not value", "a and b", "a != b", "a is not b"):
            self.assertEqual(violations(f"if {condition}: pass"), ("guard",))

    def test_nested_guard(self) -> None:
        code = "if a:\n    for item in items:\n        if item: pass"
        self.assertEqual(violations(code), ("guard",))

    def test_line_widths(self) -> None:
        self.assertEqual(violations("#" + "x" * TEXT_WIDTH), ("width",))
        self.assertEqual(violations("x" * (WIDTH + 1)), ("width",))

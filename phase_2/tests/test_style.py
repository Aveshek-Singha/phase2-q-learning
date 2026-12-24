"""Probe the checker using source strings without executing them."""
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from settings import Json
from tests.limits import Code, LIMIT, LINES, TEXT_WIDTH, WIDTH
from tests.style import audit, scan
from tests.sources import get_cell, get_cells, join_code


def list_violations(code: str) -> tuple[Code, ...]:
    return tuple(row.code for row in scan("probe", code) if row.code)


class Audit(TestCase):
    def test_named_result_preserves_location_and_metrics(self) -> None:
        result, = scan("probe", "def f(x: int) -> int: return x")
        self.assertEqual(result.filename, "probe")
        self.assertEqual(result.line, 1)
        self.assertEqual(result.lines, 1)
        self.assertEqual(result.parameters, 1)
        self.assertFalse(result.code)

    def test_typed_function_at_limit(self) -> None:
        code = "def f() -> None:\n" + "    pass\n" * (LINES - 1)
        self.assertEqual(list_violations(code), ())
        self.assertEqual(list_violations(code + "    pass"), (Code.FUNCTION,))

    def test_lambda_requires_typed_replacement(self) -> None:
        for code in ("lambda: None", "lambda value: value"):
            self.assertEqual(list_violations(code), (Code.FUNCTION,))

    def test_keyword_only_parameter_counts(self) -> None:
        code = "def f(a: int, b: int, /, c: int, *, d: int) -> None: pass"
        self.assertEqual(list_violations(code), (Code.FUNCTION,))

    def test_missing_return_annotation(self) -> None:
        self.assertEqual(list_violations("def f(): pass"), (Code.FUNCTION,))

    def test_only_receivers_may_omit_annotations(self) -> None:
        self.assertEqual(list_violations("def f(self) -> None: pass"), ())
        untyped = "def f(value) -> None: pass"
        self.assertEqual(list_violations(untyped), (Code.FUNCTION,))

    def test_invalid_guards(self) -> None:
        for condition in ("not value", "a and b", "a != b", "a is not b"):
            errors = list_violations(f"if {condition}: pass")
            self.assertEqual(errors, (Code.GUARD,))

    def test_nested_guard(self) -> None:
        code = "if a:\n    for item in items:\n        if item: pass"
        self.assertEqual(list_violations(code), (Code.GUARD,))

    def test_line_widths(self) -> None:
        comment = "#" + "x" * TEXT_WIDTH
        self.assertEqual(list_violations(comment), (Code.WIDTH,))
        self.assertEqual(list_violations("x" * (WIDTH + 1)), (Code.WIDTH,))

    def test_class_over_limit(self) -> None:
        code = "class Example:\n" + "    pass\n" * LIMIT
        self.assertEqual(list_violations(code), (Code.CLASS,))

    def test_file_over_limit(self) -> None:
        with TemporaryDirectory() as folder:
            path = Path(folder) / "probe.py"
            path.write_text("\n" * (LIMIT + 1), encoding="utf8")
            result, = audit(path)
            self.assertEqual(result.code, Code.FILE)

    def test_notebook_code_cell(self) -> None:
        text = '{"cells":[{"cell_type":"code","source":["def f(): pass"]}]}'
        with TemporaryDirectory() as folder:
            path = Path(folder) / "probe.ipynb"
            path.write_text(text, encoding="utf8")
            result, = audit(path)
            self.assertEqual(result.code, Code.FUNCTION)

    def test_invalid_notebook_structure(self) -> None:
        invalid: list[Json] = [None, {}]
        for value in invalid:
            with self.assertRaises(ValueError):
                get_cells(value)
        with self.assertRaises(ValueError):
            get_cell(None)

    def test_code_text_requires_strings(self) -> None:
        self.assertEqual(join_code("pass"), "pass")
        with self.assertRaises(ValueError):
            join_code(["pass", None])

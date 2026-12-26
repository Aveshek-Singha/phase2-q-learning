"""Find conditions that are nested, combined or negative."""
import ast
from collections.abc import Iterator

from tests.limits import BANNED, CHOICES, Choice, Code, Result


def is_plain(test: ast.expr) -> bool:
    found = tuple(item for item in ast.walk(test) if isinstance(item, BANNED))
    return found == ()


def has_nested(node: ast.If) -> bool:
    branches = (*node.body, *node.orelse)
    children = (item for branch in branches for item in ast.walk(branch))
    return any(isinstance(item, ast.If) for item in children)


def inspect_guard(name: str, node: ast.If) -> Result:
    is_simple = (has_nested(node), is_plain(node.test)) == (False, True)
    code = Code.OK if is_simple else Code.GUARD
    return Result(name, node.lineno, 0, 0, code)


def list_tests(node: Choice) -> list[ast.expr]:
    """A comprehension can filter its items with several tests."""
    if isinstance(node, ast.IfExp):
        return [node.test]
    return node.ifs


def inspect_choice(name: str, node: Choice) -> Iterator[Result]:
    """Check the conditions that stand inside an expression."""
    for test in list_tests(node):
        code = Code.OK if is_plain(test) else Code.GUARD
        yield Result(name, test.lineno, 0, 0, code)


def inspect_conditions(name: str, node: ast.AST) -> Iterator[Result]:
    if isinstance(node, ast.If):
        yield inspect_guard(name, node)
    if isinstance(node, CHOICES):
        yield from inspect_choice(name, node)

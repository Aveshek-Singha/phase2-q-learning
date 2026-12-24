"""Audit only authored Python and notebook code."""
import ast
import json
import sys
from pathlib import Path
from collections.abc import Iterator
from tests.limits import Code, Function, Result, FUNCTIONS, RECEIVERS
from settings import ROOT
from tests.sources import read_sources
from tests.limits import LIMIT, WIDTH, LINES, NEGATIVE, PARAMETERS, TEXT_WIDTH


def get_end_line(node: Function | ast.ClassDef) -> int:
    return node.end_lineno if node.end_lineno else node.lineno


def list_parameters(args: ast.arguments) -> tuple[ast.arg, ...]:
    normal = (*args.args, *args.posonlyargs, *args.kwonlyargs)
    extra = tuple(arg for arg in (args.vararg, args.kwarg) if arg)
    return normal + extra


def is_annotated(arg: ast.arg) -> bool:
    return any((arg.annotation, arg.arg in RECEIVERS))


def is_typed(node: Function, args: tuple[ast.arg, ...]) -> bool:
    if isinstance(node, ast.Lambda):
        return False
    has_types = all(is_annotated(arg) for arg in args)
    return all((node.returns, has_types))


def inspect(name: str, node: Function) -> Result:
    lines = get_end_line(node) - node.lineno + 1
    args = list_parameters(node.args)
    is_valid = all((lines <= LINES, len(args) <= PARAMETERS,
                    is_typed(node, args)))
    code = Code.OK if is_valid else Code.FUNCTION
    return Result(name, node.lineno, lines, len(args), code)


def is_simple(node: ast.If) -> bool:
    branches = (*node.body, *node.orelse)
    children = (item for branch in branches for item in ast.walk(branch))
    has_nested = any(isinstance(item, ast.If) for item in children)
    banned = (ast.BoolOp, ast.Not, *NEGATIVE)
    is_complex = any(isinstance(item, banned) for item in ast.walk(node.test))
    return (has_nested, is_complex) == (False, False)


def inspect_node(name: str, node: ast.AST) -> Iterator[Result]:
    if isinstance(node, FUNCTIONS):
        yield inspect(name, node)
    if isinstance(node, ast.If):
        yield inspect_guard(name, node)
    if isinstance(node, ast.ClassDef):
        yield from inspect_size(name, node)


def inspect_guard(name: str, node: ast.If) -> Result:
    code = Code.OK if is_simple(node) else Code.GUARD
    return Result(name, node.lineno, 0, 0, code)


def inspect_size(name: str, node: ast.ClassDef) -> Iterator[Result]:
    if get_end_line(node) - node.lineno >= LIMIT:
        yield Result(name, node.lineno, 0, 0, Code.CLASS)


def scan(name: str, text: str) -> Iterator[Result]:
    for index, line in enumerate(text.splitlines(), 1):
        width = TEXT_WIDTH if line.lstrip().startswith(("#", '"""')) else WIDTH
        if len(line) > width:
            yield Result(name, index, 0, 0, Code.WIDTH)
    for node in ast.walk(ast.parse(text, filename=name)):
        yield from inspect_node(name, node)


def audit(path: Path) -> Iterator[Result]:
    for name, text in read_sources(path):
        is_long = len(text.splitlines()) > LIMIT
        is_oversized = all((name == path.name, is_long))
        if is_oversized:
            yield Result(name, 1, 0, 0, Code.FILE)
        yield from scan(name, text)


if __name__ == "__main__":
    paths = map(Path, sys.argv[1:]) if sys.argv[1:] else ROOT.rglob("*.py")
    rows = tuple(item for path in paths for item in audit(path))
    errors = tuple(row for row in rows if row.code)
    definitions = tuple(row for row in rows if row.lines)
    print(json.dumps(dict(
        definitions=len(definitions),
        max_lines=max((row.lines for row in definitions), default=0),
        max_parameters=max((row.parameters for row in definitions), default=0),
        violations=errors,
    )))
    sys.exit(int(bool(errors)))

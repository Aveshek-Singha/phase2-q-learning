"""Audit only authored Python and notebook code."""
import ast
import json
import sys
from pathlib import Path
from collections.abc import Iterator
from tests.limits import Function, Cell, Result, FUNCTIONS
from settings import ROOT
from tests.limits import LIMIT, WIDTH, LINES, NEGATIVE, PARAMETERS, TEXT_WIDTH


def end_line(node: Function | ast.ClassDef) -> int:
    return node.end_lineno if node.end_lineno else node.lineno


def parameters(args: ast.arguments) -> tuple[ast.arg, ...]:
    normal = (*args.args, *args.posonlyargs, *args.kwonlyargs)
    extra = tuple(arg for arg in (args.vararg, args.kwarg) if arg)
    return normal + extra


def is_typed(node: Function, args: tuple[ast.arg, ...]) -> bool:
    if isinstance(node, ast.Lambda):
        return False
    required = (arg for arg in args if arg.arg not in ("self", "cls"))
    has_types = all(arg.annotation for arg in required)
    return all((node.returns, has_types))


def inspect(name: str, node: Function) -> Result:
    lines = end_line(node) - node.lineno + 1
    args = parameters(node.args)
    is_short = lines <= LINES
    has_limit = len(args) <= PARAMETERS
    is_valid = all((is_short, has_limit, is_typed(node, args)))
    return name, node.lineno, lines, len(args), "" if is_valid else "def"


def is_simple(node: ast.If) -> bool:
    branches = (*node.body, *node.orelse)
    children = (n for branch in branches for n in ast.walk(branch))
    has_nested = any(isinstance(n, ast.If) for n in children)
    banned = (ast.BoolOp, ast.Not, *NEGATIVE)
    is_complex = any(isinstance(n, banned) for n in ast.walk(node.test))
    return (has_nested, is_complex) == (False, False)


def nodes(name: str, node: ast.AST) -> Iterator[Result]:
    if isinstance(node, FUNCTIONS):
        yield inspect(name, node)
    if isinstance(node, ast.If):
        yield name, node.lineno, 0, 0, "" if is_simple(node) else "guard"
    if isinstance(node, ast.ClassDef):
        yield from sizes(name, node)


def sizes(name: str, node: ast.ClassDef) -> Iterator[Result]:
    if end_line(node) - node.lineno >= LIMIT:
        yield name, node.lineno, 0, 0, "class"


def scan(name: str, text: str) -> Iterator[Result]:
    for index, line in enumerate(text.splitlines(), 1):
        width = TEXT_WIDTH if line.lstrip().startswith(("#", '"""')) else WIDTH
        if len(line) > width:
            yield name, index, 0, 0, "width"
    for node in ast.walk(ast.parse(text, filename=name)):
        yield from nodes(name, node)


def notebook(path: Path) -> Iterator[Result]:
    cells: list[Cell] = json.loads(path.read_bytes())["cells"]
    for index, cell in enumerate(cells, 1):
        if cell["cell_type"] == "code":
            yield from scan(f"{path.name}:{index}", "".join(cell["source"]))


def source(path: Path) -> Iterator[Result]:
    text = path.read_text(encoding="utf8")
    if len(text.splitlines()) > LIMIT:
        yield path.name, 1, 0, 0, "file"
    yield from scan(path.name, text)


def audit(path: Path) -> Iterator[Result]:
    return notebook(path) if path.suffix == ".ipynb" else source(path)


if __name__ == "__main__":
    paths = map(Path, sys.argv[1:]) if sys.argv[1:] else ROOT.rglob("*.py")
    rows = tuple(item for path in paths for item in audit(path))
    errors = tuple(row for row in rows if row[-1])
    print(json.dumps(dict(definitions=sum(row[2] > 0 for row in rows),
                          max_lines=max((row[2] for row in rows), default=0),
                          max_parameters=max((r[3] for r in rows), default=0),
                          violations=errors)))
    sys.exit(int(bool(errors)))

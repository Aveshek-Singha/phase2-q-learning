import ast
from enum import StrEnum
from typing import NamedTuple

NOTEBOOK = ".ipynb"
LIMIT = 100
WIDTH = 79
TEXT_WIDTH = 72
BANNED = (ast.BoolOp, ast.Not, ast.NotEq, ast.NotIn, ast.IsNot)
LINES = 7
PARAMETERS = 3
FUNCTIONS = (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda)
CHOICES = (ast.comprehension, ast.IfExp)
type Function = ast.FunctionDef | ast.AsyncFunctionDef | ast.Lambda
type Choice = ast.comprehension | ast.IfExp
RECEIVERS = ("self", "cls")


class Code(StrEnum):
    OK = ""
    FUNCTION = "def"
    GUARD = "guard"
    CLASS = "class"
    WIDTH = "width"
    FILE = "file"


class Result(NamedTuple):
    filename: str
    line: int
    lines: int
    parameters: int
    code: Code


class CellSource(NamedTuple):
    name: str
    text: str


class NotebookRun(NamedTuple):
    """The text of every code cell and the names defined at the end."""

    texts: list[str]
    names: dict[str, object]

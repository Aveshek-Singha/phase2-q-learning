import ast
from enum import StrEnum
from typing import NamedTuple

NOTEBOOK = ".ipynb"
LIMIT = 100
WIDTH = 79
TEXT_WIDTH = 72
NEGATIVE = (ast.NotEq, ast.NotIn, ast.IsNot)
LINES = 7
PARAMETERS = 3
FUNCTIONS = (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda)
type Function = ast.FunctionDef | ast.AsyncFunctionDef | ast.Lambda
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

import ast
from typing import TypedDict

LIMIT = 100
WIDTH = 79
TEXT_WIDTH = 72
NEGATIVE = (ast.NotEq, ast.NotIn, ast.IsNot)
LINES = 7
PARAMETERS = 3
FUNCTIONS = (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda)
type Function = ast.FunctionDef | ast.AsyncFunctionDef | ast.Lambda
type Result = tuple[str, int, int, int, str]


class Cell(TypedDict):
    cell_type: str
    source: str | list[str]

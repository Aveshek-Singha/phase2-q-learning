"""Describe the parts of a saved notebook that the tests read."""
from typing import TypedDict


class Output(TypedDict, total=False):
    """Printed text. A chart has none."""

    text: list[str]


class Cell(TypedDict):
    cell_type: str
    source: list[str]


class CodeCell(Cell):
    outputs: list[Output]


type CodeCells = tuple[CodeCell, ...]


class Book(TypedDict):
    cells: CodeCells

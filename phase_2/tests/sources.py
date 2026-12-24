"""Read Python files and notebook code cells for the style checks."""
from collections.abc import Iterator
from pathlib import Path

from json_input import decode_file
from settings import Json
from tests.limits import NOTEBOOK, CellSource


def read_sources(path: Path) -> Iterator[CellSource]:
    if path.suffix == NOTEBOOK:
        yield from read_notebook(path)
        return
    yield CellSource(path.name, path.read_text(encoding="utf8"))


def get_cells(data: Json) -> list[Json]:
    if isinstance(data, dict):
        cells = data.get("cells")
        return parse_cells(cells)
    raise ValueError("Expected notebook object")


def parse_cells(value: Json) -> list[Json]:
    if isinstance(value, list):
        return value
    raise ValueError("Expected notebook cells")


def parse_line(value: Json) -> str:
    if isinstance(value, str):
        return value
    raise ValueError("Expected code text")


def join_code(value: Json) -> str:
    if isinstance(value, list):
        return "".join(parse_line(line) for line in value)
    return parse_line(value)


def read_notebook(path: Path) -> Iterator[CellSource]:
    cells = get_cells(decode_file(path))
    for index, value in enumerate(cells, 1):
        cell = get_cell(value)
        if cell.get("cell_type") == "code":
            text = join_code(cell.get("source"))
            yield CellSource(f"{path.name}:{index}", text)


def get_cell(value: Json) -> dict[str, Json]:
    if isinstance(value, dict):
        return value
    raise ValueError("Expected notebook cell object")

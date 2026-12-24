"""Read Python files and notebook code cells for the style checks."""
from collections.abc import Iterator
from pathlib import Path

from json_input import decode_file
from settings import Json
from tests.limits import NOTEBOOK, CellSource


def sources(path: Path) -> Iterator[CellSource]:
    if path.suffix == NOTEBOOK:
        yield from notebook(path)
        return
    yield CellSource(path.name, path.read_text(encoding="utf8"))


def get_cells(data: Json) -> list[Json]:
    if isinstance(data, dict):
        cells = data.get("cells")
        return cell_list(cells)
    raise ValueError("Expected notebook object")


def cell_list(value: Json) -> list[Json]:
    if isinstance(value, list):
        return value
    raise ValueError("Expected notebook cells")


def source_line(value: Json) -> str:
    if isinstance(value, str):
        return value
    raise ValueError("Expected code text")


def code_text(value: Json) -> str:
    if isinstance(value, list):
        return "".join(source_line(line) for line in value)
    return source_line(value)


def notebook(path: Path) -> Iterator[CellSource]:
    cells = get_cells(decode_file(path))
    for index, value in enumerate(cells, 1):
        cell = get_cell(value)
        if cell.get("cell_type") == "code":
            text = code_text(cell.get("source"))
            yield CellSource(f"{path.name}:{index}", text)


def get_cell(value: Json) -> dict[str, Json]:
    if isinstance(value, dict):
        return value
    raise ValueError("Expected notebook cell object")

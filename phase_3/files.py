"""Write tables and settings to disk and read tables again."""
import csv
import json
from pathlib import Path

from artifacts import Row, ScoreRow
from settings import Json
from study import JobRow
from team_models import TeamRow
from training import Tally


def write_table(path: Path, rows: tuple[Row, ...]) -> None:
    with path.open("w", newline="", encoding="utf8") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(rows[0]._fields)
        writer.writerows(rows)


def parse_row[Item: (Tally, ScoreRow, JobRow, TeamRow)](
    model: type[Item], texts: list[str]
) -> Item:
    """Turn every text back into the type of its column."""
    kinds = model.__annotations__.values()
    pairs = zip(kinds, texts, strict=True)
    return model._make(kind(text) for kind, text in pairs)


def read_table[Item: (Tally, ScoreRow, JobRow, TeamRow)](
    path: Path, model: type[Item]
) -> tuple[Item, ...]:
    with path.open(newline="", encoding="utf8") as stream:
        _, *lines = csv.reader(stream)
    return tuple(parse_row(model, line) for line in lines)


def write_json(path: Path, data: Json) -> None:
    text = json.dumps(data, indent=2) + "\n"
    path.write_text(text, encoding="utf8", newline="\n")

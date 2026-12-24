import json
from pathlib import Path
from typing import get_args, get_origin

from settings import CONFIG as CONFIG
from settings import ROOT as ROOT
from settings import (
    ConfigurationError, Evaluation, Experiment, Field, Model, Rovers, Section,
    Settings, Transport,
)
from validation import require
from validation import validate as validate


def is_type(value: Field, kind: type[Field]) -> bool:
    if get_origin(kind) is tuple:
        return is_sequence(value, kind)
    if kind is float:
        return type(value) in (int, float)
    return type(value) is kind


def is_sequence(value: Field, kind: type[Field]) -> bool:
    if isinstance(value, tuple):
        element, length = get_args(kind)
        is_size_valid = any((length is Ellipsis, len(value) == 2))
        is_valid = all(is_type(item, element) for item in value)
        return all((is_size_valid, is_valid))
    return False


def section(model: type[Model], data: Section) -> Model:
    require(set(data) == set(model._fields), model.__name__)
    for name, kind in model.__annotations__.items():
        require(is_type(data[name], kind), name)
    return model._make(data[key] for key in model._fields)


def parse(path: Path) -> Settings:
    data: dict[str, Section] = json.loads(
        path.read_bytes(), parse_constant=invalid
    )
    require(set(data) == set(Settings._fields), "sections")
    return build(data)


def build(data: dict[str, Section]) -> Settings:
    return Settings(
        section(Transport, freeze(data["transport"])),
        section(Rovers, freeze(data["rovers"])),
        section(Evaluation, freeze(data["evaluation"])),
        section(Experiment, freeze(data["experiment"])),
    )


def invalid(value: str) -> float:
    raise ConfigurationError(value)


def freeze(data: Section) -> Section:
    return {
        key: tuple(value) if isinstance(value, list) else value
        for key, value in data.items()
    }


BOARD, LAKE, TESTS, STUDY = validate(parse(CONFIG))

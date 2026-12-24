from pathlib import Path
from typing import cast, get_args, get_origin

from json_input import decode_file
from settings import CONFIG as CONFIG
from settings import ROOT as ROOT
from settings import (
    BOARD_KEY, LAKE_KEY, STUDY_KEY, TEST_KEY,
    ConfigurationError, Evaluation, Experiment, Field, Json, Model, Number,
    Rovers, Section, Settings, Transport,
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
        return is_tuple_valid(value, kind)
    return False


def is_tuple_valid(items: tuple[Number, ...], kind: type[Field]) -> bool:
    types = get_args(kind)
    if types[-1:] == (Ellipsis,):
        return all(is_type(item, types[0]) for item in items)
    if len(items) == len(types):
        return all(is_type(item, spec) for item, spec in zip(items, types))
    return False


def section(model: type[Model], data: Section) -> Model:
    require(set(data) == set(model._fields), model.__name__)
    for name, kind in model.__annotations__.items():
        require(is_type(data[name], kind), name)
    return model._make(data[key] for key in model._fields)


def parse(path: Path) -> Settings:
    data = decode_file(path)
    if isinstance(data, dict):
        return unpack(data)
    raise ConfigurationError("Expected object at root")


def unpack(data: dict[str, Json]) -> Settings:
    require(set(data) == set(Settings._fields), "sections")
    for key, value in data.items():
        require(isinstance(value, dict), f"Expected object for {key}")
    return build(cast(dict[str, Section], data))


def build(data: dict[str, Section]) -> Settings:
    return Settings(
        section(Transport, freeze(data[BOARD_KEY])),
        section(Rovers, freeze(data[LAKE_KEY])),
        section(Evaluation, freeze(data[TEST_KEY])),
        section(Experiment, freeze(data[STUDY_KEY])),
    )


def freeze(data: Section) -> Section:
    return {
        key: tuple(value) if isinstance(value, list) else value
        for key, value in data.items()
    }


BOARD, LAKE, TESTS, STUDY = validate(parse(CONFIG))

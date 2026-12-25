from pathlib import Path
from sys import float_info
from typing import get_args, get_origin

from json_input import decode_file
from settings import CONFIG as CONFIG
from settings import ROOT as ROOT
from settings import (
    BOARD_KEY, LAKE_KEY, STUDY_KEY, TEST_KEY,
    ConfigurationError, Evaluation, Experiment, Field, Json, Model, Number,
    RawSection, Rovers, Settings, Transport,
)
from study_checks import check_study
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


def parse_number(value: Json, name: str) -> Number:
    if isinstance(value, bool):
        raise ConfigurationError(name)
    if isinstance(value, (int, float)):
        require(abs(value) <= float_info.max, name)
        return value
    raise ConfigurationError(name)


def parse_field(value: Json, name: str, kind: type[Field]) -> Field:
    if isinstance(value, list):
        result: Field = tuple(parse_number(item, name) for item in value)
    else:
        result = parse_number(value, name)
    require(is_type(result, kind), name)
    return result


def parse_section(model: type[Model], data: RawSection) -> Model:
    require(set(data) == set(model._fields), model.__name__)
    schema = model.__annotations__
    values = (
        parse_field(data[key], key, schema[key]) for key in model._fields
    )
    return model._make(values)


def parse(path: Path) -> Settings:
    data = decode_file(path)
    if isinstance(data, dict):
        return unpack(data)
    raise ConfigurationError("Expected object at root")


def get_section(data: RawSection, key: str) -> RawSection:
    value = data[key]
    if isinstance(value, dict):
        return value
    raise ConfigurationError(f"Expected object for {key}")


def unpack(data: RawSection) -> Settings:
    require(set(data) == set(Settings._fields), "sections")
    return build(data)


def build(data: RawSection) -> Settings:
    return Settings(
        parse_section(Transport, get_section(data, BOARD_KEY)),
        parse_section(Rovers, get_section(data, LAKE_KEY)),
        parse_section(Evaluation, get_section(data, TEST_KEY)),
        parse_section(Experiment, get_section(data, STUDY_KEY)),
    )


def load_settings(path: Path) -> Settings:
    return check_study(validate(parse(path)))


BOARD, LAKE, TESTS, STUDY = load_settings(CONFIG)

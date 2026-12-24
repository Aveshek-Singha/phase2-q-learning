import json
import logging
from math import isfinite
from pathlib import Path
from typing import cast, get_args, get_origin

from settings import CONFIG as CONFIG
from settings import ROOT as ROOT
from settings import (
    ConfigurationError, Evaluation, Experiment, Field, Json, Model, Pairs,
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


def unique(pairs: Pairs) -> dict[str, Json]:
    data = dict(pairs)
    require(len(data) == len(pairs), "Duplicate JSON key")
    return data


def finite(text: str) -> float:
    value = float(text)
    require(isfinite(value), f"Nonfinite number: {value!r}")
    return value


def read_json(path: Path) -> Json:
    data: Json = json.loads(
        path.read_bytes(), parse_constant=finite,
        object_pairs_hook=unique, parse_float=finite,
    )
    return data


def load(path: Path) -> Json:
    try:
        return read_json(path)
    except (OSError, ValueError) as error:
        logging.getLogger(__name__).error("Config error: %s", error)
        raise ConfigurationError(f"Invalid JSON or file: {error}") from error


def parse(path: Path) -> Settings:
    data = load(path)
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
        section(Transport, freeze(data["transport"])),
        section(Rovers, freeze(data["rovers"])),
        section(Evaluation, freeze(data["evaluation"])),
        section(Experiment, freeze(data["experiment"])),
    )


def freeze(data: Section) -> Section:
    return {
        key: tuple(value) if isinstance(value, list) else value
        for key, value in data.items()
    }


BOARD, LAKE, TESTS, STUDY = validate(parse(CONFIG))

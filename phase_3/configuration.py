"""Read config.json and report every input error."""
import json
import logging
from pathlib import Path
from sys import float_info

from rules import CONFIG
from settings import (
    KINDS, LEARNING_KEY, REWARDS_KEY, TRAINING_KEY, ConfigurationError, Json,
    Learning, Model, Number, Pairs, Rewards, Section, Settings, Training,
)
from validation import require, validate


def create_unique(pairs: Pairs) -> Section:
    data = dict(pairs)
    require(len(data) == len(pairs), "Duplicate JSON key")
    return data


def parse_json(raw: bytes) -> Json:
    data: Json = json.loads(raw, object_pairs_hook=create_unique)
    return data


def decode_file(path: Path) -> Json:
    try:
        return parse_json(path.read_bytes())
    except (OSError, ValueError, RecursionError) as error:
        logging.getLogger(__name__).error("Config error: %s", error)
        raise ConfigurationError(f"Invalid JSON or file: {error}") from error


def get_section(data: Json, fields: tuple[str, ...]) -> Section:
    """Every field must be present, and no other field may be."""
    if isinstance(data, dict):
        require(set(data) == set(fields), f"Expected fields {fields}")
        return data
    raise ConfigurationError(f"Expected object with {fields}")


def parse_number(value: Json, name: str, kind: type[Number]) -> Number:
    """JSON true and false are not numbers here."""
    if isinstance(value, (int, float)):
        require(type(value) in KINDS[kind], f"Wrong type for {name}")
        require(abs(value) <= float_info.max, f"{name} is not finite")
        return value
    raise ConfigurationError(f"Wrong type for {name}")


def parse_section(model: type[Model], data: Json) -> Model:
    section = get_section(data, model._fields)
    kinds = model.__annotations__
    return model._make(
        parse_number(section[name], name, kinds[name])
        for name in model._fields
    )


def load_settings(path: Path) -> Settings:
    root = get_section(decode_file(path), Settings._fields)
    rewards = parse_section(Rewards, root[REWARDS_KEY])
    learning = parse_section(Learning, root[LEARNING_KEY])
    training = parse_section(Training, root[TRAINING_KEY])
    return validate(Settings(rewards, learning, training))


SETTINGS = load_settings(CONFIG)

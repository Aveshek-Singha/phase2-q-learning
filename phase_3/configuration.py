"""Read config.json and report every input error."""
import json
import logging
from pathlib import Path

from rules import CONFIG
from settings import (
    REWARDS_KEY, ConfigurationError, Json, Pairs, Rewards, Section, Settings,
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


def parse_integer(value: Json, name: str) -> int:
    """JSON true and false are not numbers here."""
    if type(value) is int:
        return value
    raise ConfigurationError(f"Expected integer for {name}")


def parse_rewards(data: Json) -> Rewards:
    names = Rewards._fields
    section = get_section(data, names)
    return Rewards(*(parse_integer(section[name], name) for name in names))


def load_settings(path: Path) -> Settings:
    root = get_section(decode_file(path), Settings._fields)
    return validate(Settings(parse_rewards(root[REWARDS_KEY])))


SETTINGS = load_settings(CONFIG)

"""Decode configuration files and report input errors."""
import json
import logging
from math import isfinite
from pathlib import Path

from settings import ConfigurationError, Json, Pairs
from validation import require


def create_unique(pairs: Pairs) -> dict[str, Json]:
    data = dict(pairs)
    require(len(data) == len(pairs), "Duplicate JSON key")
    return data


def parse_finite(text: str) -> float:
    value = float(text)
    require(isfinite(value), f"Nonfinite number: {value!r}")
    return value


def parse_json(raw: bytes) -> Json:
    data: Json = json.loads(
        raw, parse_constant=parse_finite,
        object_pairs_hook=create_unique, parse_float=parse_finite,
    )
    return data


def load(path: Path) -> bytes:
    return path.read_bytes()


def decode_file(path: Path) -> Json:
    try:
        return parse_json(load(path))
    except (OSError, ValueError, RecursionError) as error:
        logging.getLogger(__name__).error("Config error: %s", error)
        raise ConfigurationError(f"Invalid JSON or file: {error}") from error

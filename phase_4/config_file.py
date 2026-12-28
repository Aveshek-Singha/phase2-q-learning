"""Read the limits of the search from config.json."""
from pathlib import Path

from bounds import MOST_TICKS
from json_input import decode_file
from parsing import get_section, parse_integer
from validation import require
from world import Limits


def load_limits(path: Path) -> Limits:
    section = get_section(decode_file(path), Limits._fields)
    values = (parse_integer(section[name]) for name in Limits._fields)
    limits = Limits(*values)
    require(min(limits) > 0, f"Limits must be positive, got {limits}")
    require(max(limits) <= MOST_TICKS, f"{limits} exceeds {MOST_TICKS}")
    return limits

"""Read maze.json and refuse a maze that the game cannot use."""
from pathlib import Path

from blueprint_checks import check_blueprint
from ghosts import Ghost, Leg
from json_input import decode_file
from layout import (
    GATE_KEY, GHOST_START_KEY, GHOSTS_KEY, LEGS_KEY, NAME_KEY,
    RESTART_KEY, START_KEY, WALLS_KEY, Blueprint,
)
from parsing import (
    get_section, parse_integer, parse_list, parse_row, parse_rows, parse_text,
)
from settings import Json
from shapes import Box, Cell, Point


def parse_ghost(value: Json) -> Ghost:
    section = get_section(value, Ghost._fields)
    name = parse_text(section[NAME_KEY])
    start = parse_row(Point, section[GHOST_START_KEY])
    restart = parse_integer(section[RESTART_KEY])
    return Ghost(name, start, restart, parse_rows(Leg, section[LEGS_KEY]))


def parse_blueprint(value: Json) -> Blueprint:
    root = get_section(value, Blueprint._fields)
    start = parse_row(Cell, root[START_KEY])
    gate = parse_row(Box, root[GATE_KEY])
    walls = parse_rows(Box, root[WALLS_KEY])
    ghosts = tuple(map(parse_ghost, parse_list(root[GHOSTS_KEY])))
    return Blueprint(start, gate, walls, ghosts)


def load_blueprint(path: Path) -> Blueprint:
    return check_blueprint(parse_blueprint(decode_file(path)))

"""Check that maze.json is read completely and errors are logged."""
import json
from logging import ERROR
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from blueprint_file import load_blueprint, parse_blueprint
from ghosts import Leg
from json_input import decode_file
from layout import Blueprint
from parsing import get_section
from rules import MAZE_FILE
from settings import ConfigurationError, Json
from tests.scenes import BLUEPRINT


def load_text(text: str) -> Blueprint:
    with TemporaryDirectory() as folder:
        path = Path(folder) / MAZE_FILE.name
        path.write_text(text, encoding="utf8")
        return load_blueprint(path)


def change_root(changes: dict[str, Json]) -> Json:
    """The content of maze.json with some changed fields."""
    root = get_section(decode_file(MAZE_FILE), Blueprint._fields)
    return root | changes


class SavedMaze(TestCase):
    def test_board(self) -> None:
        self.assertEqual(BLUEPRINT.start, (14, 9))
        self.assertEqual(BLUEPRINT.gate, (282, 242, 42, 2))
        self.assertEqual(len(BLUEPRINT.walls), 38)
        self.assertEqual(BLUEPRINT.walls[-1], (360, 540, 126, 6))

    def test_ghosts(self) -> None:
        starts = (287, 259), (287, 199), (255, 259), (319, 259)
        names = "Pinky", "Blinky", "Inky", "Clyde"
        ghosts = BLUEPRINT.ghosts
        self.assertEqual(tuple(ghost.start for ghost in ghosts), starts)
        self.assertEqual(tuple(ghost.name for ghost in ghosts), names)

    def test_routes(self) -> None:
        ghosts = BLUEPRINT.ghosts
        counts = tuple(len(ghost.legs) for ghost in ghosts)
        restarts = tuple(ghost.restart for ghost in ghosts)
        self.assertEqual(counts, (18, 28, 31, 17))
        self.assertEqual(restarts, (0, 0, 0, 2))
        self.assertEqual(ghosts[-1].legs[-1], Leg(15, 0, 9))


class Errors(TestCase):
    def test_broken_json_is_logged(self) -> None:
        with self.assertLogs("json_input", level=ERROR):
            with self.assertRaisesRegex(ConfigurationError, "Invalid JSON"):
                load_text('{"start":')

    def test_missing_field(self) -> None:
        with self.assertRaisesRegex(ConfigurationError, "Expected fields"):
            load_text("{}")

    def test_loaded_maze_is_checked(self) -> None:
        text = json.dumps(change_root({"start": [0, 19]}))
        with self.assertRaisesRegex(ConfigurationError, "outside the grid"):
            load_text(text)

    def test_parsing_leaves_the_checks_to_loading(self) -> None:
        outside = change_root({"start": [0, 19]})
        self.assertEqual(parse_blueprint(outside).start, (0, 19))

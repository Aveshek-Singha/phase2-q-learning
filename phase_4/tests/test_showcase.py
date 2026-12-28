"""Check the course and the end of the demo."""
from logging import INFO
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from film import Film
from game import start_turn
from scene_style import FRAMES_PER_TICK, LAST_FRAMES
from showcase import has_save_option, report_end, run_demo, save_in_new_folder
from tests.corridors import create_game, hide_from
from tests.scenes import BLUEPRINT
from world import GameError

FILM = Film(BLUEPRINT, ())
LAST_LINE = "Move 324: 209 of 209 dots eaten"


class Options(TestCase):
    def test_window_is_the_default(self) -> None:
        self.assertIs(has_save_option([]), False)
        self.assertIs(has_save_option(["--save"]), True)


class Ending(TestCase):
    def test_food_that_is_left_is_an_error(self) -> None:
        game = create_game(hide_from(0), 0, 3, 5)
        with self.assertLogs("showcase", INFO) as logs:
            with self.assertRaisesRegex(GameError, "2 dots are left"):
                report_end(game, start_turn(game))
        self.assertIn("Move 0: 0 of 2 dots eaten", logs.output[0])


class Course(TestCase):
    def setUp(self) -> None:
        self.show = self.enterContext(patch("showcase.show_film"))
        self.save = self.enterContext(patch("showcase.save_film"))
        self.folder = Path(self.enterContext(TemporaryDirectory()))
        self.enterContext(patch("showcase.PROJECT", self.folder))
        self.logs = self.enterContext(self.assertLogs("showcase", INFO))

    def test_window_shows_the_whole_game(self) -> None:
        run_demo([])
        frames = tuple(self.show.call_args.args[0].frames)
        self.assertIn(LAST_LINE, self.logs.output[-1])
        self.assertEqual(frames[-1].plan.caption, LAST_LINE)
        self.assertEqual(len(frames), 324 * FRAMES_PER_TICK + LAST_FRAMES)
        self.save.assert_not_called()

    def test_option_saves_the_game(self) -> None:
        run_demo(["--save"])
        self.assertEqual(self.save.call_args.args[0].blueprint, BLUEPRINT)
        self.show.assert_not_called()

    def test_every_film_gets_its_own_folder(self) -> None:
        save_in_new_folder(FILM)
        save_in_new_folder(FILM)
        used = {call.args[1].parent for call in self.save.call_args_list}
        folders = set(self.folder.glob("outputs/phase_4/*"))
        self.assertEqual(used, folders)
        self.assertEqual(len(folders), 2)

    def test_log_names_the_file_without_the_project_folder(self) -> None:
        save_in_new_folder(FILM)
        _, message = (record.getMessage() for record in self.logs.records)
        path = self.save.call_args.args[1].relative_to(self.folder)
        self.assertEqual(message, f"Saved {path}")
        self.assertEqual(path.name, "pac_man.gif")

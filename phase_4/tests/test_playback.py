"""Check the window and the saved file with very short films."""
import re
from collections.abc import Iterator
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

import matplotlib.pyplot as plt
from matplotlib.backends.backend_agg import FigureCanvasAgg

from film import Film, Frame, ScreenError
from playback import save_film, show_film
from shapes import Cell
from tests.pictures import FRAME, change_way
from tests.scenes import BLUEPRINT

OTHER = change_way(Cell(0, 0), Cell(1, 0))
# Matplotlib names the window system of a canvas here.
SCREEN = "required_interactive_framework"
# In a GIF, these bytes come before the duration of each picture.
DURATION = re.compile(rb"\x21\xf9\x04.(..)", re.DOTALL)


def close_after_first() -> Iterator[Frame]:
    """Someone closes the window while the film is running."""
    yield FRAME
    plt.close()
    yield OTHER


class Playback(TestCase):
    def setUp(self) -> None:
        """Agg draws without a screen."""
        plt.switch_backend("agg")
        self.addCleanup(plt.close, "all")
        self.show = self.enterContext(patch("playback.plt.show"))
        self.draw = self.enterContext(patch("playback.Scene.show"))
        self.paint = self.enterContext(patch.object(FigureCanvasAgg, "draw"))


class NoScreen(Playback):
    def test_missing_screen_is_an_error(self) -> None:
        with self.assertRaisesRegex(ScreenError, "Use --save"):
            show_film(Film(BLUEPRINT, (FRAME,)))
        self.show.assert_not_called()


class Window(Playback):
    def setUp(self) -> None:
        """Pretend that Agg has a screen."""
        super().setUp()
        self.enterContext(patch.object(FigureCanvasAgg, SCREEN, "test"))

    def check_window(self, _: Frame) -> None:
        keys = plt.rcParams.find_all("keymap").values()
        self.assertFalse(any(keys))
        self.assertEqual(plt.rcParams["toolbar"], "None")
        self.assertEqual(plt.get_figlabels(), ["Pac-Man with A*"])

    def test_window_shows_every_picture_and_closes(self) -> None:
        show_film(Film(BLUEPRINT, (FRAME, OTHER)))
        shown = [call.args for call in self.draw.call_args_list]
        self.show.assert_called_once_with(block=False)
        self.assertEqual(shown, [(FRAME,), (OTHER,)])
        self.assertEqual(self.paint.call_count, 2)
        self.assertEqual(plt.get_fignums(), [])

    def test_closed_window_ends_the_film(self) -> None:
        show_film(Film(BLUEPRINT, close_after_first()))
        self.draw.assert_called_once_with(FRAME)

    def test_window_has_a_title_but_no_buttons_and_keys(self) -> None:
        self.draw.side_effect = self.check_window
        show_film(Film(BLUEPRINT, (FRAME,)))
        self.draw.assert_called_once_with(FRAME)

    def test_settings_return_after_the_film(self) -> None:
        before = plt.rcParams.copy()
        show_film(Film(BLUEPRINT, (FRAME,)))
        self.assertEqual(plt.rcParams, before)


def save(*frames: Frame) -> bytes:
    with TemporaryDirectory() as folder:
        path = Path(folder) / "film.gif"
        save_film(Film(BLUEPRINT, frames), path)
        return path.read_bytes()


class SavedFile(TestCase):
    def test_file_holds_every_picture_for_the_same_time(self) -> None:
        """Five hundredths of a second make 20 pictures in a second."""
        data = save(FRAME, OTHER, FRAME)
        self.assertEqual(data[:6], b"GIF89a")
        self.assertEqual(DURATION.findall(data), [b"\x05\x00"] * 3)

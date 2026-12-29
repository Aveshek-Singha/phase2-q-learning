"""Show a film in a window or save it as a GIF."""
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.animation import PillowWriter
from matplotlib.figure import Figure

from film import Film, Frame, ScreenError
from scene import Scene
from scene_style import (
    FILE_DPI, FRAMES_PER_SECOND, HEIGHT, PAUSE, WIDTH, WINDOW_DPI,
    WINDOW_SETTINGS, WINDOW_TITLE,
)


def check_screen(figure: Figure) -> None:
    """Without a screen, Matplotlib would draw but show nothing."""
    if figure.canvas.required_interactive_framework:
        return
    raise ScreenError("No window can open here. Use --save instead.")


def open_window() -> Figure:
    size = WIDTH, HEIGHT
    figure = plt.figure(WINDOW_TITLE, figsize=size, dpi=WINDOW_DPI)
    check_screen(figure)
    plt.show(block=False)
    return figure


def show_frame(scene: Scene, frame: Frame) -> None:
    """Nothing more is drawn after someone has closed the window."""
    if plt.fignum_exists(scene.figure.number):
        scene.show(frame)
        scene.figure.canvas.draw()
        scene.figure.canvas.start_event_loop(PAUSE)


def show_film(film: Film) -> None:
    """The window closes by itself after the last picture."""
    with plt.rc_context(dict(WINDOW_SETTINGS)):
        scene = Scene(open_window(), film.blueprint)
        for frame in film.frames:
            show_frame(scene, frame)
        plt.close(scene.figure)


def save_film(film: Film, path: Path) -> None:
    scene = Scene(Figure((WIDTH, HEIGHT)), film.blueprint)
    writer = PillowWriter(FRAMES_PER_SECOND)
    with writer.saving(scene.figure, path, FILE_DPI):
        for frame in film.frames:
            scene.show(frame)
            writer.grab_frame()

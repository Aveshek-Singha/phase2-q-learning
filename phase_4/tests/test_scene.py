"""Check what a scene shows after each picture."""
from unittest import TestCase

import numpy as np
from matplotlib.figure import Figure
from matplotlib.lines import Line2D

from film import Frame
from scene import Scene
from scene_style import LOOKS
from shapes import Cell
from tests.pictures import FRAME, GHOSTS, change_way
from tests.scenes import BLUEPRINT


def show(*frames: Frame) -> Scene:
    scene = Scene(Figure(), BLUEPRINT)
    for frame in frames:
        scene.show(frame)
    return scene


def read_points(marks: Line2D) -> list[list[float]]:
    points: list[list[float]] = np.asarray(marks.get_xydata()).tolist()
    return points


class Picture(TestCase):
    def test_caption_and_food(self) -> None:
        scene = show(FRAME)
        self.assertEqual(scene.caption.get_text(), "Move 7")
        self.assertEqual(read_points(scene.food), [[63, 65]])

    def test_marks_have_their_colors(self) -> None:
        scene = show(FRAME)
        marks = scene.food, scene.way, scene.eyes
        colors = tuple(line.get_color() for line in marks)
        self.assertEqual(colors, tuple(look.color for look in LOOKS))

    def test_way_leads_from_pac_man_to_the_food(self) -> None:
        points = read_points(show(FRAME).way)
        self.assertEqual(points, [[48, 35], [63, 35], [63, 65]])

    def test_actors_stand_in_their_places(self) -> None:
        scene = show(FRAME)
        self.assertEqual(scene.pac_man.center, FRAME.actors[0])
        lefts = [ghost.get_xy()[:, 0].mean() for ghost in scene.ghosts]
        gaps = [place.left for place in GHOSTS]
        np.testing.assert_allclose(np.diff(lefts), np.diff(gaps))

    def test_every_ghost_has_two_eyes(self) -> None:
        points = read_points(show(FRAME).eyes)
        self.assertEqual(len(points), 8)
        self.assertEqual(points[:3], [[28, 92], [38, 92], [58, 92]])

    def test_next_picture_replaces_the_last_one(self) -> None:
        south = change_way(Cell(0, 0), Cell(1, 0))
        done = FRAME._replace(plan=FRAME.plan._replace(food=frozenset()))
        scene = show(done, south, change_way())
        self.assertEqual(read_points(scene.way), [[48, 35]])
        self.assertEqual(read_points(scene.food), [[63, 65]])
        self.assertEqual(scene.pac_man.theta1, 125)

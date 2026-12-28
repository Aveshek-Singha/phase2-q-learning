"""Check when an actor touches a wall."""
from unittest import TestCase

from geometry import has_overlap, is_free, place_actor
from shapes import Box, Cell, Point

ACTOR_BOX = Box(100, 200, 32, 32)
# Walls of 6 by 6 pixels that touch the box from each side.
NEIGHBORS = (
    Box(94, 210, 6, 6), Box(132, 210, 6, 6),
    Box(110, 194, 6, 6), Box(110, 232, 6, 6),
)
# One pixel toward the box.
INWARD = (1, 0), (-1, 0), (0, 1), (0, -1)


class Overlaps(TestCase):
    def test_shared_edge_is_no_overlap(self) -> None:
        for wall in NEIGHBORS:
            self.assertFalse(has_overlap(ACTOR_BOX, wall))
            self.assertFalse(has_overlap(wall, ACTOR_BOX))

    def test_one_pixel_is_an_overlap(self) -> None:
        for wall, (right, down) in zip(NEIGHBORS, INWARD, strict=True):
            closer = Box(wall.left + right, wall.top + down, 6, 6)
            self.assertTrue(has_overlap(ACTOR_BOX, closer))
            self.assertTrue(has_overlap(closer, ACTOR_BOX))

    def test_wall_inside_the_actor(self) -> None:
        self.assertTrue(has_overlap(ACTOR_BOX, Box(110, 210, 2, 2)))


class Actors(TestCase):
    def test_cells_become_pixels(self) -> None:
        self.assertEqual(place_actor(Cell(0, 0)), Point(17, 19))
        self.assertEqual(place_actor(Cell(14, 9)), Point(287, 439))

    def test_one_wall_is_enough_to_block(self) -> None:
        point = Point(100, 200)
        self.assertTrue(is_free(point, ()))
        self.assertTrue(is_free(point, NEIGHBORS))
        self.assertFalse(is_free(point, (*NEIGHBORS, Box(131, 231, 6, 6))))

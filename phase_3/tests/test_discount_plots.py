"""Check that every training of the comparison is in its place."""
from unittest import TestCase

from discount_plots import draw_discounts
from jobs import create_row
from study import Job
from tests.exams import create_exam
from tests.marks import read_points

ROWS = (
    create_row(Job(0.9, 101), create_exam(80, 90)),
    create_row(Job(0.8, 102), create_exam(95)),
)


class Comparison(TestCase):
    def setUp(self) -> None:
        self.figure = draw_discounts(ROWS)
        self.axis, = self.figure.axes

    def test_marks_show_the_weakest_share_of_each_discount(self) -> None:
        first, second, target = map(read_points, self.axis.lines)
        self.assertEqual((first, second), ([[80, 0]], [[95, 1]]))
        self.assertEqual(target, [[75, 0], [75, 1]])

    def test_seeds_and_discounts_are_named(self) -> None:
        seeds = [text.get_text() for text in self.axis.texts]
        self.assertEqual(seeds, ["seed 101", "seed 102"])
        names = [text.get_text() for text in self.axis.get_yticklabels()]
        self.assertEqual(names, ["Discount 0.9", "Discount 0.8"])
        self.assertTrue(self.axis.yaxis_inverted())

    def test_legend_explains_the_line_and_the_dots(self) -> None:
        texts = self.figure.legends[0].get_texts()
        names = [text.get_text() for text in texts]
        self.assertEqual(names, ["Required by the assignment", "One training"])

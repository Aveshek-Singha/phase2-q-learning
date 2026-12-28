"""Check how JSON values become rows of whole numbers."""
from unittest import TestCase

from parsing import (
    get_section, parse_integer, parse_list, parse_row, parse_rows, parse_text,
)
from settings import ConfigurationError, Json
from shapes import Box, Cell


class Values(TestCase):
    def test_whole_numbers(self) -> None:
        self.assertEqual(parse_integer(-30), -30)
        values: tuple[Json, ...] = (None, "1", True, 1.0, [1])
        for value in values:
            with self.assertRaisesRegex(ConfigurationError, "whole number"):
                parse_integer(value)

    def test_texts(self) -> None:
        self.assertEqual(parse_text("Pinky"), "Pinky")
        with self.assertRaisesRegex(ConfigurationError, "a text"):
            parse_text(1)

    def test_lists(self) -> None:
        self.assertEqual(parse_list([1]), [1])
        with self.assertRaisesRegex(ConfigurationError, "a list"):
            parse_list("12")


class Rows(TestCase):
    def test_rows_keep_their_type(self) -> None:
        cells = parse_rows(Cell, [[1, 2], [3, 4]])
        self.assertEqual(cells, (Cell(1, 2), Cell(3, 4)))
        self.assertIsInstance(cells[0], Cell)

    def test_row_needs_every_number(self) -> None:
        for numbers in ([1, 2, 3], [1, 2, 3, 4, 5]):
            values: Json = list(numbers)
            with self.assertRaisesRegex(ConfigurationError, "height"):
                parse_row(Box, values)


class Sections(TestCase):
    def test_all_fields_and_no_others(self) -> None:
        data: Json = {"row": 1, "column": 2}
        self.assertEqual(get_section(data, Cell._fields), data)
        wrong: tuple[Json, ...] = ({"row": 1}, {"row": 1, "column": 2, "": 3})
        for value in wrong:
            with self.assertRaisesRegex(ConfigurationError, "Expected fields"):
                get_section(value, Cell._fields)

    def test_section_is_an_object(self) -> None:
        with self.assertRaisesRegex(ConfigurationError, "an object"):
            get_section([1, 2], Cell._fields)

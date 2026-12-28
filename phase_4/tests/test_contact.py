"""Check contacts within a tick with gaps worked out by hand."""
from fractions import Fraction
from unittest import TestCase

from contact import find_overlap, has_contact
from motion import Motion
from shapes import Point

STANDING = Motion(Point(0, 0), Point(0, 0))
EASTWARD = Motion(Point(0, 0), Point(30, 0))
SOUTHWARD = Motion(Point(0, 0), Point(0, 30))


class Overlaps(TestCase):
    def test_constant_gap(self) -> None:
        self.assertEqual(find_overlap(31, 0), (0, 1))
        self.assertEqual(find_overlap(-31, 0), (0, 1))
        self.assertEqual(find_overlap(32, 0), (0, 0))

    def test_changing_gap(self) -> None:
        """A gap of 40 pixels shrinks to 32 after 8 of 30 pixels."""
        self.assertEqual(find_overlap(40, -30), (Fraction(8, 30), 1))
        self.assertEqual(find_overlap(-40, 30), (Fraction(8, 30), 1))
        self.assertEqual(find_overlap(20, 30), (0, Fraction(12, 30)))


class Contacts(TestCase):
    def assert_contact(self, ghost: Motion, pac_man: Motion) -> None:
        self.assertTrue(has_contact(pac_man, ghost))
        self.assertTrue(has_contact(ghost, pac_man))

    def assert_apart(self, ghost: Motion, pac_man: Motion) -> None:
        self.assertFalse(has_contact(pac_man, ghost))
        self.assertFalse(has_contact(ghost, pac_man))

    def test_standing_actors(self) -> None:
        near, far = Point(31, 31), Point(32, 0)
        self.assert_contact(Motion(near, near), STANDING)
        self.assert_apart(Motion(far, far), STANDING)

    def test_swapped_places(self) -> None:
        self.assert_contact(Motion(Point(60, 0), Point(0, 0)), EASTWARD)

    def test_contact_only_at_the_start_or_the_end(self) -> None:
        self.assert_contact(Motion(Point(-31, 0), Point(-31, 0)), EASTWARD)
        self.assert_contact(Motion(Point(61, 0), Point(61, 0)), EASTWARD)

    def test_edges_that_meet_are_no_contact(self) -> None:
        self.assert_apart(Motion(Point(-32, 0), Point(-32, 0)), EASTWARD)
        self.assert_apart(Motion(Point(62, 0), Point(62, 0)), EASTWARD)

    def test_contact_only_in_the_middle(self) -> None:
        """They overlap between 8/30 and 12/30 of the tick."""
        ghost = Motion(Point(40, 20), Point(40, 50))
        self.assert_contact(ghost, EASTWARD)

    def test_corners_that_pass_at_the_same_moment(self) -> None:
        """One overlap ends at 8/30, just when the other one starts."""
        self.assert_apart(Motion(Point(40, 24), Point(40, 54)), EASTWARD)
        self.assert_apart(Motion(Point(24, 40), Point(54, 40)), SOUTHWARD)

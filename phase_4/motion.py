"""Movements and time spans within one tick."""
from fractions import Fraction
from typing import NamedTuple

from shapes import Point


class Motion(NamedTuple):
    """An actor moves at a steady speed for the whole tick."""

    start: Point
    end: Point


class Span(NamedTuple):
    """An empty span ends where it starts or even before."""

    start: Fraction
    end: Fraction

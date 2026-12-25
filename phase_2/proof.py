"""Describe the exact check of a frozen policy."""
from collections.abc import Callable
from typing import NamedTuple

from fleet import Kind, Move, Rover


class View(NamedTuple):
    """All that a rover sees when it picks an action."""

    rover: Rover
    is_flooded: bool


type Views = frozenset[View]
type Expand = Callable[[Views], Views]
type Steps = dict[View, Move]


class Proof(NamedTuple):
    """Reached views of one type and the faults among them.

    In a wrong view the rover ends its move in the lake in the state
    of the other type. From a stuck view it can never deliver.
    """

    reached: int
    wrong: tuple[View, ...]
    stuck: tuple[View, ...]


LAKE_STATES = (False, True)
# The state in which each type should cross. Training never sees it.
CROSSING_STATES = {Kind.TYPE_A: False, Kind.TYPE_B: True}

"""Describe a courier task and the path taken so far."""
from typing import NamedTuple


class Layout(NamedTuple):
    size: int
    goal: int
    item: int
    start: int


class PathState(NamedTuple):
    """Pickup is the step that collected the item, or None before it."""

    cells: tuple[int, ...]
    pickup: int | None
    reward: int

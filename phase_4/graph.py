"""What A* needs to know about a task and what it finds."""
from collections.abc import Iterable, Mapping
from typing import NamedTuple, Protocol


class Problem[Node](Protocol):
    """Every step costs 1, and the estimate of a goal must be 0.

    One step may lower the estimate by at most 1. The estimate is then
    never too high, and a closed node already has its best cost.
    """

    @property
    def start(self) -> Node: ...

    def list_steps(self, node: Node) -> Iterable[Node]: ...

    def estimate_cost(self, node: Node) -> int: ...

    def is_goal(self, node: Node) -> bool: ...


class Entry[Node](NamedTuple):
    """An open node. A* compares the fields from left to right.

    The total is f = g + h: the cost so far plus the estimated rest. A
    tie goes to the smaller estimate and then to the older entry.
    """

    total: int
    estimate: int
    order: int
    path: tuple[Node, ...]


class Search[Node](NamedTuple):
    problem: Problem[Node]
    frontier: tuple[Entry[Node], ...]
    costs: Mapping[Node, int]
    explored: tuple[Node, ...]
    order: int


class SearchResult[Node](NamedTuple):
    """The path is empty if no goal can be reached."""

    path: tuple[Node, ...]
    explored: tuple[Node, ...]

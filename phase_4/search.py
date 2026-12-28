"""A* finds a shortest path to the nearest goal.

The open and closed nodes change in place. Copying them in every step
would make a long search slow.
"""
from collections.abc import Iterator
from heapq import heappop, heappush
from itertools import count

from graph import Entry, Problem, SearchResult


class Search[Node]:
    def __init__(self, problem: Problem[Node]) -> None:
        self.problem = problem
        self.order = count()
        self.heap: list[Entry[Node]] = []
        self.costs: dict[Node, int] = {}
        self.parents: dict[Node, Node] = {}
        self.closed: dict[Node, None] = {}

    def open_node(self, node: Node, cost: int) -> None:
        """Remember the best cost so far, which is g."""
        self.costs[node] = cost
        estimate = self.problem.estimate_cost(node)
        entry = Entry(cost + estimate, estimate, next(self.order), node)
        heappush(self.heap, entry)

    def close_nodes(self) -> Iterator[Node]:
        while self.heap:
            node = heappop(self.heap).node
            if node in self.closed:
                continue
            self.closed[node] = None
            yield node

    def expand(self, node: Node) -> None:
        cost = self.costs[node] + 1
        for neighbor in self.problem.list_steps(node):
            if cost < self.costs.get(neighbor, cost + 1):
                self.parents[neighbor] = node
                self.open_node(neighbor, cost)

    def trace_path(self, node: Node) -> tuple[Node, ...]:
        """Follow the parents back to the start."""
        if node in self.parents:
            return *self.trace_path(self.parents[node]), node
        return (node,)


def start_search[Node](problem: Problem[Node]) -> Search[Node]:
    search = Search(problem)
    search.open_node(problem.start, 0)
    return search


def find_path[Node](problem: Problem[Node]) -> SearchResult[Node]:
    search = start_search(problem)
    for node in search.close_nodes():
        if problem.is_goal(node):
            return SearchResult(search.trace_path(node), tuple(search.closed))
        search.expand(node)
    return SearchResult((), tuple(search.closed))

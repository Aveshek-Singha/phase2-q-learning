"""A* with immutable snapshots and a stable priority queue."""
from bisect import bisect_left
from functools import partial, reduce
from itertools import accumulate, repeat
from types import MappingProxyType

from graph import Entry, Problem, Search, SearchResult


def start_search[Node](problem: Problem[Node]) -> Search[Node]:
    start = problem.start
    estimate = problem.estimate_cost(start)
    first = Entry(estimate, estimate, 0, (start,))
    costs = MappingProxyType({start: 0})
    return Search(problem, (first,), costs, (), 1)


def insert[Node](state: Search[Node], item: Entry[Node]) -> Search[Node]:
    queue = state.frontier
    index = bisect_left(queue, item)
    updated = (*queue[:index], item, *queue[index:])
    cost = item.total - item.estimate
    costs = MappingProxyType({**state.costs, item.path[-1]: cost})
    return state._replace(frontier=updated, costs=costs, order=state.order + 1)


def relax[Node](
    path: tuple[Node, ...], state: Search[Node], node: Node,
) -> Search[Node]:
    if len(path) >= state.costs.get(node, len(path) + 1):
        return state
    h = state.problem.estimate_cost(node)
    return insert(state, Entry(len(path) + h, h, state.order, (*path, node)))


def expand[Node](state: Search[Node], _: Search[Node]) -> Search[Node]:
    item = state.frontier[0]
    rest = state._replace(frontier=state.frontier[1:])
    if is_stale(state):
        return rest
    return expand_path(rest, item.path)


def expand_path[Node](
    state: Search[Node], path: tuple[Node, ...],
) -> Search[Node]:
    explored = (*state.explored, path[-1])
    current = state._replace(explored=explored)
    neighbors = state.problem.list_steps(path[-1])
    return reduce(partial(relax, path), neighbors, current)


def is_stale[Node](state: Search[Node]) -> bool:
    item = state.frontier[0]
    return item.total - item.estimate > state.costs[item.path[-1]]


def has_ended[Node](state: Search[Node]) -> bool:
    if len(state.frontier) == 0:
        return True
    if is_stale(state):
        return False
    return state.problem.is_goal(state.frontier[0].path[-1])


def find_path[Node](problem: Problem[Node]) -> SearchResult[Node]:
    initial = start_search(problem)
    state = next(filter(has_ended, accumulate(repeat(initial), expand)))
    if len(state.frontier) == 0:
        return SearchResult((), state.explored)
    path = state.frontier[0].path
    return SearchResult(path, (*state.explored, path[-1]))

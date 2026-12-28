"""List the best moves for one layout and the route they form."""
from charts import Arrow, Arrows, Lane, Ways
from encoding import list_ends
from exam import Policy
from movement import shift
from rules import CELLS
from shuttle import LOADS, Layout, Observation


def create_arrow(policy: Policy, view: Observation) -> Arrow:
    return Arrow(view.cell, shift(view.cell, policy[view]))


def follow_arrows(ways: Ways, start: int) -> Arrows:
    """Use every arrow once at most, so a circle ends too."""
    if start in ways:
        others = {cell: ways[cell] for cell in ways.keys() - {start}}
        return ways[start], *follow_arrows(others, ways[start].end)
    return ()


def list_ways(policy: Policy, view: Observation, target: int) -> Ways:
    """The target has no arrow, because the load changes there."""
    cells = sorted(set(range(CELLS)) - {target})
    views = (view._replace(cell=cell) for cell in cells)
    return {item.cell: create_arrow(policy, item) for item in views}


def create_lane(policy: Policy, layout: Layout, has_item: bool) -> Lane:
    view = Observation(0, *layout, has_item)
    origin, target = list_ends(view)
    ways = list_ways(policy, view, target)
    route = follow_arrows(ways, origin)
    return Lane(tuple(ways.values()), route, target)


def has_arrived(lane: Lane) -> bool:
    return lane.route[-1].end == lane.target


def is_solved(policy: Policy, layout: Layout) -> bool:
    """Tell whether a courier alone finds the way to B and back."""
    lanes = (create_lane(policy, layout, has_item) for has_item in LOADS)
    return all(map(has_arrived, lanes))

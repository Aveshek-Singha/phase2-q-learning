"""List what a policy does in every situation its rovers can reach."""
from itertools import product

import numpy as np

from chart_axes import locate
from chart_data import Arrow, Map, Panel
from fleet import Kind, Move
from proof import LAKE_STATES
from rover_style import ARROW_GAP, LANE
from settings import Rovers
from values import Policy
from verify_policy import list_steps


def create_map(lake: Rovers, policy: Policy, panel: Panel) -> Map:
    """The lake may flip on the way, so routes can start midway."""
    steps = list_steps(lake, policy, panel.kind)
    views = sorted(view for view in steps if view[-1] == panel.is_flooded)
    return Map(lake, panel, tuple(steps[view] for view in views))


def list_maps(lake: Rovers, policy: Policy) -> tuple[Map, ...]:
    panels = map(Panel._make, product(Kind, LAKE_STATES))
    return tuple(create_map(lake, policy, panel) for panel in panels)


def is_stay(move: Move) -> bool:
    return move.start.cell == move.end.cell


def create_arrow(move: Move, size: int) -> Arrow:
    """Keep to one side, so that both directions stay visible."""
    start = np.array(locate(move.start.cell, size))
    step = locate(move.end.cell, size) - start
    side = step[::-1] * (-LANE, LANE)
    tail = start + step * ARROW_GAP + side
    return Arrow(*tail, *step * (1 - 2 * ARROW_GAP))

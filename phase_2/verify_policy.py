"""Check a frozen policy in every view its rovers can reach.

The check assumes that the lake may flip or stay after every step. All
rovers act under the same lake state. So without wrong views the types
never meet in the lake and Type A never touches water.
"""
from functools import partial

from fleet import Kind, Move
from proof import (
    CROSSING_STATES, LAKE_STATES, Expand, Proof, Steps, View, Views,
)
from rovers import (
    check_policy, create_rover, encode_rover, has_delivered, move_rover,
)
from settings import Rovers
from values import Policy


def choose_move(lake: Rovers, policy: Policy, view: View) -> Move:
    return move_rover(lake, view.rover, policy[encode_rover(lake, *view)])


def list_next(move: Move) -> Views:
    """The lake may have any state after the move."""
    return frozenset(View(move.end, state) for state in LAKE_STATES)


def grow_views(views: Views, expand: Expand) -> Views:
    """Add views until nothing new appears."""
    found = views | expand(views)
    if found == views:
        return views
    return grow_views(found, expand)


def expand_forward(lake: Rovers, policy: Policy, views: Views) -> Views:
    moves = (choose_move(lake, policy, view) for view in views)
    return frozenset[View]().union(*map(list_next, moves))


def expand_backward(steps: Steps, views: Views) -> Views:
    """Find the views from which one step can lead into the group."""
    return frozenset(
        view for view, move in steps.items()
        if views.intersection(list_next(move))
    )


def list_steps(lake: Rovers, policy: Policy, kind: Kind) -> Steps:
    """Follow the policy from the pad in both lake states."""
    pad = create_rover(lake, kind)
    starts = frozenset(View(pad, state) for state in LAKE_STATES)
    views = grow_views(starts, partial(expand_forward, lake, policy))
    return {view: choose_move(lake, policy, view) for view in views}


def is_wrong(lake: Rovers, view: View, move: Move) -> bool:
    """Entering and staying both count, leaving does not."""
    is_inside = move.end.cell == lake.lake
    is_opposite = view.is_flooded ^ CROSSING_STATES[view.rover.kind]
    return all((is_inside, is_opposite))


def find_stuck(steps: Steps) -> Views:
    delivering = frozenset(
        view for view, move in steps.items() if has_delivered(move)
    )
    finishing = grow_views(delivering, partial(expand_backward, steps))
    return frozenset(steps) - finishing


def verify_type(lake: Rovers, policy: Policy, kind: Kind) -> Proof:
    steps = list_steps(lake, policy, kind)
    wrong = (step[0] for step in steps.items() if is_wrong(lake, *step))
    stuck = find_stuck(steps)
    return Proof(len(steps), tuple(sorted(wrong)), tuple(sorted(stuck)))


def verify_policy(lake: Rovers, policy: Policy) -> tuple[Proof, ...]:
    check_policy(lake, policy)
    return tuple(verify_type(lake, policy, kind) for kind in Kind)


def is_proven(proofs: tuple[Proof, ...]) -> bool:
    """A proven policy may still go around the lake."""
    faults = tuple(view for row in proofs for view in row.wrong + row.stuck)
    return faults == ()

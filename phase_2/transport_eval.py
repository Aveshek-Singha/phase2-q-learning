"""Test a frozen courier policy on every start and item pair."""
from itertools import product

from journey import Check, Layout, Summary, Trip
from settings import Transport
from transport import encode, is_delivered, move, reset
from values import Policy


def follow_policy(trip: Trip, policy: Policy, remaining: int) -> Trip:
    """Move without exploration or learning, up to the move limit."""
    is_finished = any((is_delivered(*trip), remaining == 0))
    if is_finished:
        return trip
    path = move(*trip, policy[encode(*trip)])
    return follow_policy(Trip(trip.layout, path), policy, remaining - 1)


def evaluate(policy: Policy, board: Transport) -> tuple[Trip, ...]:
    cells = range(board.size ** 2)
    return tuple(
        run_case(Layout(board, item, start), policy)
        for start, item in product(cells, cells)
    )


def run_case(layout: Layout, policy: Policy) -> Trip:
    trip = Trip(layout, reset(layout))
    return follow_policy(trip, policy, layout.board.test_limit)


def has_passed(check: Check) -> bool:
    return all(is_delivered(*trip) for trip in check.trips)


def is_distinct(layout: Layout) -> bool:
    places = (layout.board.goal, layout.item, layout.start)
    return len(set(places)) == len(places)


def select_distinct(check: Check) -> Check:
    """Leave out cases where the start, item or goal overlap."""
    trips = tuple(trip for trip in check.trips if is_distinct(trip.layout))
    return Check(check.episode, trips)


def count_steps(trip: Trip) -> int:
    return len(trip.path.cells) - 1


def calculate_distance(start: int, target: int, size: int) -> int:
    """Diagonal moves make the longer axis the shortest route."""
    pairs = zip(divmod(start, size), divmod(target, size))
    return max(abs(before - after) for before, after in pairs)


def calculate_shortest(layout: Layout) -> int:
    """Measure results only. Training never sees this distance."""
    board, item, start = layout
    pickup = calculate_distance(start, item, board.size)
    return pickup + calculate_distance(item, board.goal, board.size)


def measure_trip(trip: Trip) -> int:
    return calculate_shortest(trip.layout)


def summarize(check: Check) -> Summary:
    delivered = tuple(trip for trip in check.trips if is_delivered(*trip))
    shortest = sum(map(measure_trip, delivered))
    extra = sum(map(count_steps, delivered)) - shortest
    worst = max(map(count_steps, check.trips))
    cases = len(check.trips)
    return Summary(check.episode, cases, len(delivered), worst, extra)

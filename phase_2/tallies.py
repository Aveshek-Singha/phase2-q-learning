"""Count what happened to the fleet in training and test runs."""
from functools import reduce
from operator import add

from fleet import Event, Events, Kind
from hazards import list_active
from rovers import has_delivered
from survey import Activity
from training import Counts


def count_moves(events: tuple[Event, ...]) -> Counts:
    reward = sum(event.reward for event in events)
    return Counts(reward=reward, moves=len(events))


def count_deliveries(events: tuple[Event, ...]) -> Counts:
    """Count the finished trips of each type."""
    moves = tuple(event.move for event in events)
    kinds = tuple(move.end.kind for move in moves if has_delivered(move))
    west, north = map(kinds.count, Kind)
    return Counts(deliveries_a=west, deliveries_b=north)


def count_harm(events: tuple[Event, ...]) -> Counts:
    """One collision can hit several rovers."""
    hits = sum(event.harm.has_collision for event in events)
    soaked = sum(event.harm.has_water for event in events)
    return Counts(collisions=int(hits > 0), hits=hits, soaked=soaked)


def add_counts[Tally: (Counts, Activity)](
    first: Tally, second: Tally
) -> Tally:
    return type(first)(*map(add, first, second))


def count_events(events: Events) -> Counts:
    active = list_active(events)
    counters = (count_moves, count_deliveries, count_harm)
    return reduce(add_counts, (count(active) for count in counters))

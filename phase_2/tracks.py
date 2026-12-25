"""Follow one rover and count how it uses the lake."""
from functools import reduce

from directions import WAIT
from fleet import FLAG_VALUES, Move, Rover
from rovers import has_delivered
from settings import Rovers
from survey import ENTRIES, STAYS, Activity, Route, Scene, Track
from tallies import add_counts


def create_track(rover: Rover) -> Track:
    return Track(rover.kind, Route(rover.cell), Activity())


def is_crossing(lake: Rovers, previous: int, move: Move) -> bool:
    """Leaving on the entry side or sideways is not a crossing."""
    middle = move.start.cell
    is_straight = move.end.cell - middle == middle - previous
    return all((middle == lake.lake, is_straight))


def add_crossing(lake: Rovers, route: Route, move: Move) -> frozenset[bool]:
    if is_crossing(lake, route.previous, move):
        return route.crossed | {move.start.has_sample}
    return route.crossed


def extend_route(lake: Rovers, route: Route, move: Move) -> Route:
    """A rover that keeps its cell adds nothing to its route."""
    if move.end.cell == move.start.cell:
        return route
    crossed = add_crossing(lake, route, move)
    return Route(move.start.cell, crossed, route.distance + 1)


def count_stay(scene: Scene, move: Move) -> Activity:
    if move.end.cell == scene.lake.lake:
        return STAYS[scene.is_flooded]
    return Activity()


def count_lake(scene: Scene, move: Move) -> Activity:
    """Count an entry into the lake or one more step inside it."""
    if move.end.cell == move.start.cell:
        return count_stay(scene, move)
    if move.end.cell == scene.lake.lake:
        return ENTRIES[move.end.has_sample, scene.is_flooded]
    return Activity()


def count_wait(move: Move) -> Activity:
    return Activity(waits=int(move.action == WAIT))


def count_trip(route: Route) -> Activity:
    """Direct trips cross the lake on the way out and back."""
    if len(route.crossed) == FLAG_VALUES:
        return Activity(crossings=1, distance=route.distance)
    return Activity(detours=1, distance=route.distance)


def close_trip(track: Track) -> Track:
    total = add_counts(track.activity, count_trip(track.route))
    return Track(track.kind, Route(track.route.previous), total)


def update_track(scene: Scene, track: Track, move: Move) -> Track:
    counts = (track.activity, count_lake(scene, move), count_wait(move))
    route = extend_route(scene.lake, track.route, move)
    updated = Track(track.kind, route, reduce(add_counts, counts))
    if has_delivered(move):
        return close_trip(updated)
    return updated

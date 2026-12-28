"""Count the results of a test by the distance between A and B."""
from itertools import compress

from exam import MEASURED, Case, Cases, Score, Trips
from rules import SIZE
from scores import create_score
from shuttle import Layout, Place


def measure_distance(layout: Layout) -> int:
    """Count the moves of the shortest way."""
    places = (divmod(cell, SIZE) for cell in layout)
    return sum(abs(end - start) for start, end in zip(*places, strict=True))


def list_distances(cases: Cases) -> list[int]:
    return sorted({measure_distance(case.layout) for case in cases})


def is_match(case: Case, distance: int) -> bool:
    """Only the starts at B decide."""
    is_counted = case.places[MEASURED] is Place.DROPOFF
    return all((is_counted, measure_distance(case.layout) == distance))


def score_distance(cases: Cases, trips: Trips, distance: int) -> Score:
    matches = (is_match(case, distance) for case in cases)
    return create_score(tuple(compress(trips, matches)))

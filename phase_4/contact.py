"""Find out whether two actors touch at any moment of a tick."""
from fractions import Fraction
from functools import lru_cache

from bounds import CACHED_SPANS, NEVER, TICK_END, TICK_START, WHOLE_TICK
from motion import Motion, Span
from rules import ACTOR
from shapes import Point


def measure_gap(first: Point, second: Point) -> tuple[int, int]:
    return second.left - first.left, second.top - first.top


@lru_cache(maxsize=CACHED_SPANS)
def find_overlap(gap: int, change: int) -> Span:
    """When two actors overlap on one axis while their gap changes."""
    if change:
        edges = Fraction(-ACTOR - gap, change), Fraction(ACTOR - gap, change)
        return Span(max(min(edges), TICK_START), min(max(edges), TICK_END))
    return WHOLE_TICK if abs(gap) < ACTOR else NEVER


# They touch while they overlap on both axes at the same time.
def has_contact(first: Motion, second: Motion) -> bool:
    gaps = measure_gap(first.start, second.start)
    later = measure_gap(first.end, second.end)
    return has_shared_time(gaps, later)


# Reuse exact results for equal relative motions anywhere in the maze.
@lru_cache(maxsize=CACHED_SPANS)
def has_shared_time(
    gaps: tuple[int, int], later: tuple[int, int],
) -> bool:
    pairs = zip(gaps, later, strict=True)
    across, down = (find_overlap(gap, end - gap) for gap, end in pairs)
    return max(across.start, down.start) < min(across.end, down.end)

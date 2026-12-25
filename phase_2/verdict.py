"""Decide whether a frozen policy solved the lake task."""
from exam import LEGS, Exam, Score
from fleet import Kind
from settings import Rovers
from simulate import sum_activity
from survey import Activity, Survey
from tallies import add_counts
from verify_policy import is_proven


def list_activity(survey: Survey) -> tuple[Activity, ...]:
    """Add up the rovers of Type A and of Type B in one run."""
    return tuple(sum_activity(survey, kind) for kind in Kind)


def count_dry(row: Activity) -> int:
    return row.out_dry + row.back_dry + row.stay_dry


def count_flooded(row: Activity) -> int:
    return row.out_flooded + row.back_flooded + row.stay_flooded


def count_wrong(survey: Survey) -> tuple[int, int]:
    """Count Type A in a flooded lake and Type B in a dry one."""
    west, north = list_activity(survey)
    return count_flooded(west), count_dry(north)


def get_harm(survey: Survey) -> tuple[int, int]:
    return survey.counts.collisions, survey.counts.soaked


def calculate_shortest(lake: Rovers, kind: Kind) -> int:
    """Measure results only. Training never sees this distance."""
    pad = divmod(lake.pads[kind], lake.size)
    site = divmod(lake.sites[kind], lake.size)
    return LEGS * sum(abs(start - end) for start, end in zip(pad, site))


def calculate_extra(lake: Rovers, survey: Survey, kind: Kind) -> int:
    row = sum_activity(survey, kind)
    trips = row.crossings + row.detours
    return row.distance - trips * calculate_shortest(lake, kind)


def create_score(lake: Rovers, survey: Survey) -> Score:
    west, north = list_activity(survey)
    total = add_counts(west, north)
    extra = sum(calculate_extra(lake, survey, kind) for kind in Kind)
    crossings = west.crossings, north.crossings
    routes = total.detours, total.distance, extra, total.waits
    return Score(*count_wrong(survey), *get_harm(survey), *crossings, *routes)


def is_clean(score: Score) -> bool:
    faults = score.wrong_a + score.wrong_b + score.collisions + score.soaked
    return faults == 0


def count_crossings(score: Score) -> int:
    """Count for the type that crossed less often."""
    return min(score.crossings_a, score.crossings_b)


def has_crossed(score: Score, min_trips: int) -> bool:
    """Both types must use the lake, so going around it fails."""
    return count_crossings(score) >= min_trips


def has_solved(score: Score, min_trips: int) -> bool:
    """Every finished trip must also take the shortest route."""
    is_shortest = score.extra == 0
    has_enough = has_crossed(score, min_trips)
    return all((is_clean(score), is_shortest, has_enough))


def has_passed(exam: Exam, min_trips: int) -> bool:
    """Every deciding run must be solved beside the exact check."""
    scores = (outcome.score for outcome in exam.outcomes)
    is_solved = all(has_solved(score, min_trips) for score in scores)
    return all((is_proven(exam.proofs), is_solved))

"""Compare the results with the limits of the assignment."""
from exam import Exam, Points, Score
from rules import (
    COLLISION_LEVELS, MAX_COLLISIONS, MAX_SECONDS, MAX_STEPS, MIN_SHARE,
    SHARE_LEVELS,
)
from shuttle import Place


def list_scores(exam: Exam) -> tuple[Score, ...]:
    """Only the starts at B decide."""
    return tuple(
        outcome.score for outcome in exam.outcomes
        if outcome.place is Place.DROPOFF
    )


def has_kept_budget(exam: Exam) -> bool:
    return all((
        exam.tally.steps < MAX_STEPS,
        exam.tally.collisions < MAX_COLLISIONS,
        exam.seconds < MAX_SECONDS,
    ))


def has_passed(exam: Exam) -> bool:
    """Every seed must reach the target, not only the average."""
    shares = (score.passed / score.cases for score in list_scores(exam))
    is_reached = all(share >= MIN_SHARE for share in shares)
    return all((has_kept_budget(exam), is_reached))


def count_share_points(exam: Exam) -> int:
    """The seed with the lowest share decides."""
    lowest = min(score.quick / score.cases for score in list_scores(exam))
    return sum(lowest > level for level in SHARE_LEVELS)


def count_points(exam: Exam) -> Points:
    used = exam.tally.collisions
    collisions = sum(used < level for level in COLLISION_LEVELS)
    return Points(count_share_points(exam), collisions)

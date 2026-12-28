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


def calculate_share(count: int, cases: int) -> float:
    return count / cases


def has_reached(passed: int, cases: int) -> bool:
    """Tell whether enough of the starts passed."""
    return calculate_share(passed, cases) >= MIN_SHARE


def has_kept_budget(exam: Exam) -> bool:
    total = exam.history[-1]
    return all((
        total.steps < MAX_STEPS,
        total.collisions < MAX_COLLISIONS,
        exam.seconds < MAX_SECONDS,
    ))


def has_passed(exam: Exam) -> bool:
    """Every seed must reach the target, not only the average."""
    is_reached = all(
        has_reached(score.passed, score.cases) for score in list_scores(exam)
    )
    return all((has_kept_budget(exam), is_reached))


def count_share_points(exam: Exam) -> int:
    """The seed with the lowest share decides."""
    scores = list_scores(exam)
    lowest = min(calculate_share(row.quick, row.cases) for row in scores)
    return sum(lowest > level for level in SHARE_LEVELS)


def count_points(exam: Exam) -> Points:
    used = exam.history[-1].collisions
    collisions = sum(used < level for level in COLLISION_LEVELS)
    return Points(count_share_points(exam), collisions)

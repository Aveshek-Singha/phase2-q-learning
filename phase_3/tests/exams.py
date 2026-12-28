"""Share test results with a chosen share of passed starts."""
from exam import Exam, Outcome, Score
from shuttle import Place
from training import Tally


def create_outcome(passed: int) -> Outcome:
    """Out of 100 starts at B, the others were late."""
    late = 100 - passed
    score = Score(100, passed, passed, shared=0, collided=0, late=late)
    return Outcome(501, Place.DROPOFF, score)


def create_exam(*passed: int) -> Exam:
    """Each number stands for one seed. Training used nothing up."""
    outcomes = tuple(map(create_outcome, passed))
    return Exam(outcomes, (Tally(),), seconds=0)

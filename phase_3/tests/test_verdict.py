"""Check the target, the budgets and the performance points."""
from unittest import TestCase

from exam import Exam, Outcome, Points, Score
from shuttle import Place
from tests.exams import create_exam, create_outcome
from training import Tally
from verdict import count_points, has_passed

FAILED = Outcome(501, Place.PICKUP, Score(100, 0, 0, 0, 100, 0))


def spend(tally: Tally) -> Exam:
    """Only the totals after the last run count."""
    return create_exam(75)._replace(history=(Tally(), tally))


class Target(TestCase):
    def test_three_quarters_are_enough(self) -> None:
        self.assertTrue(has_passed(create_exam(75)))
        self.assertFalse(has_passed(create_exam(74)))

    def test_every_seed_must_reach_the_target(self) -> None:
        self.assertFalse(has_passed(create_exam(100, 74)))

    def test_starts_at_a_do_not_decide(self) -> None:
        exam = create_exam(75)
        mixed = exam._replace(outcomes=(FAILED, *exam.outcomes))
        self.assertTrue(has_passed(mixed))
        self.assertEqual(count_points(mixed), count_points(exam))


class Budget(TestCase):
    def assert_limit(self, below: Exam, reached: Exam) -> None:
        self.assertTrue(has_passed(below))
        self.assertFalse(has_passed(reached))

    def test_steps_and_collisions_have_a_limit(self) -> None:
        steps = Tally(steps=1_499_999), Tally(steps=1_500_000)
        self.assert_limit(*map(spend, steps))
        collisions = Tally(collisions=3_999), Tally(collisions=4_000)
        self.assert_limit(*map(spend, collisions))

    def test_time_has_a_limit(self) -> None:
        exam = create_exam(75)
        times = (exam._replace(seconds=time) for time in (599.9, 600))
        self.assert_limit(*times)


class Performance(TestCase):
    def count_for(self, collisions: int, *passed: int) -> Points:
        exam = create_exam(*passed)
        tally = Tally(collisions=collisions)
        return count_points(exam._replace(history=(tally,)))

    def test_share_must_exceed_each_level(self) -> None:
        shares = 85, 86, 95, 96
        points = [self.count_for(0, passed).share for passed in shares]
        self.assertEqual(points, [0, 1, 1, 2])

    def test_collisions_must_stay_below_each_level(self) -> None:
        counts = 1_000, 999, 500, 499
        points = [self.count_for(count, 75).collisions for count in counts]
        self.assertEqual(points, [0, 1, 1, 2])

    def test_lowest_seed_decides(self) -> None:
        self.assertEqual(self.count_for(0, 100, 86, 96).share, 1)

    def test_trips_of_25_moves_pass_without_points(self) -> None:
        slow = create_outcome(100)
        score = slow.score._replace(quick=70)
        exam = Exam((slow._replace(score=score),), (Tally(),), 0)
        self.assertTrue(has_passed(exam))
        self.assertEqual(count_points(exam).share, 0)

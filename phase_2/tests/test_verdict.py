"""Check that only a policy that solves the task can pass."""
from unittest import TestCase

from exam import Exam, Outcome, Score
from fleet import Kind
from proof import Proof
from survey import Activity, Route, Survey, Track
from tests.constants import FLEET
from tests.policies import LINGERING
from tests.surveys import DRY_START, run_case
from training import Counts
from verdict import calculate_shortest, create_score, has_passed
from verify_policy import verify_policy

MIN_TRIPS = 2
GOOD = Score(
    wrong_a=0, wrong_b=0, collisions=0, soaked=0, crossings_a=2,
    crossings_b=2, detours=0, distance=32, extra=0, waits=5,
)
FAULTS = ("wrong_a", "wrong_b", "collisions", "soaked", "extra")
CROSSINGS = ("crossings_a", "crossings_b")
SAFE = (Proof(16, (), ()),) * len(Kind)
# Every number differs, so a swapped field cannot stay hidden.
WEST = Activity(
    1, 2, 4, 8, 16, 32, crossings=3, detours=5, distance=70, waits=9,
)
NORTH = Activity(
    64, 128, 256, 512, 1024, 2048, crossings=11, detours=13, distance=200,
    waits=19,
)


def create_exam(*scores: Score) -> Exam:
    outcomes = tuple(Outcome(DRY_START, score) for score in scores)
    return Exam(SAFE, outcomes, diagnostics=())


def create_survey(rows: tuple[Activity, ...]) -> Survey:
    """Give one rover of each type the counts of its row."""
    pairs = zip(Kind, rows, strict=True)
    tracks = tuple(Track(kind, Route(0), row) for kind, row in pairs)
    world = run_case(LINGERING, DRY_START).world
    return Survey(world, tracks, Counts(collisions=21, soaked=23))


class Scores(TestCase):
    def test_score_takes_the_wrong_steps_of_each_type(self) -> None:
        score = create_score(FLEET, create_survey((WEST, NORTH)))
        self.assertEqual(score.wrong_a, 2 + 8 + 32)
        self.assertEqual(score.wrong_b, 64 + 256 + 1024)

    def test_score_copies_harm_and_adds_up_trips(self) -> None:
        score = create_score(FLEET, create_survey((WEST, NORTH)))
        self.assertEqual((score.collisions, score.soaked), (21, 23))
        self.assertEqual((score.crossings_a, score.crossings_b), (3, 11))
        totals = (score.detours, score.distance, score.waits)
        self.assertEqual(totals, (18, 270, 28))

    def test_extra_is_the_distance_beyond_eight_cells_a_trip(self) -> None:
        score = create_score(FLEET, create_survey((WEST, NORTH)))
        self.assertEqual(score.extra, (70 - 8 * 8) + (200 - 24 * 8))

    def test_shortest_trip_follows_the_map_of_each_type(self) -> None:
        lake = FLEET._replace(pads=(0, 2), sites=(14, 23))
        trips = tuple(calculate_shortest(lake, kind) for kind in Kind)
        self.assertEqual(trips, (12, 10))


class Verdicts(TestCase):
    def test_enough_clean_crossings_pass(self) -> None:
        self.assertTrue(has_passed(create_exam(GOOD, GOOD), MIN_TRIPS))

    def test_one_fault_in_one_run_fails(self) -> None:
        for name in FAULTS:
            exam = create_exam(GOOD, GOOD._replace(**{name: 1}))
            self.assertFalse(has_passed(exam, MIN_TRIPS), name)

    def test_each_type_must_cross_often_enough(self) -> None:
        for name in CROSSINGS:
            exam = create_exam(GOOD._replace(**{name: 1}), GOOD)
            self.assertFalse(has_passed(exam, MIN_TRIPS), name)

    def test_exact_check_alone_can_fail(self) -> None:
        proofs = verify_policy(FLEET, LINGERING)
        exam = create_exam(GOOD)._replace(proofs=proofs)
        self.assertFalse(has_passed(exam, MIN_TRIPS))

    def test_diagnostics_never_decide(self) -> None:
        bad = Outcome(DRY_START, GOOD._replace(collisions=1, crossings_a=0))
        exam = create_exam(GOOD)._replace(diagnostics=(bad,))
        self.assertTrue(has_passed(exam, MIN_TRIPS))

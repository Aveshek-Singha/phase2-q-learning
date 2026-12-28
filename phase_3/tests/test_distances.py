"""Check how results are grouped by the distance of A and B."""
from unittest import TestCase

from cases import list_cases
from distances import list_distances, measure_distance, score_distance
from exam import Case, Trip
from shuttle import Layout, Place

AT_A, AT_B = (Place.PICKUP,) * 4, (Place.DROPOFF,) * 4
NEAR, FAR = Layout(0, 1), Layout(4, 20)
SOLVED, LATE = Trip(moves=2, steps=8, legs=2), Trip(moves=25, steps=100)


class Distances(TestCase):
    def test_distance_counts_rows_and_columns(self) -> None:
        self.assertEqual(measure_distance(FAR), 8)
        self.assertEqual(measure_distance(Layout(14, 10)), 4)
        self.assertEqual(measure_distance(Layout(7, 13)), 2)

    def test_all_cases_cover_every_distance(self) -> None:
        self.assertEqual(list_distances(list_cases()), [*range(1, 9)])

    def test_only_starts_at_b_with_this_distance_count(self) -> None:
        cases = Case(NEAR, AT_B), Case(FAR, AT_B), Case(NEAR, AT_A)
        score = score_distance(cases, (SOLVED, LATE, LATE), distance=1)
        self.assertEqual((score.cases, score.passed), (1, 1))
        score = score_distance(cases, (SOLVED, LATE, LATE), distance=8)
        self.assertEqual((score.cases, score.late), (1, 1))

    def test_start_belongs_to_the_measured_courier(self) -> None:
        mixed = Place.PICKUP, *AT_B[1:]
        cases = Case(NEAR, mixed), Case(NEAR, mixed[::-1])
        score = score_distance(cases, (LATE, SOLVED), distance=1)
        self.assertEqual((score.cases, score.passed), (1, 1))

"""Check routes with policies that are easy to follow by hand."""
from unittest import TestCase

from lanes import create_lane, has_arrived, is_solved
from tests.detours import LOOP, SAME_ROW, STUCK
from tests.routes import create_policy
from tests.scenes import EMPTY, LAYOUT, LOADED


class Routes(TestCase):
    def test_route_leads_from_a_to_b(self) -> None:
        lane = create_lane(create_policy(LOOP), LAYOUT, LOADED)
        self.assertEqual(lane.route, ((10, 11), (11, 12), (12, 13), (13, 14)))
        self.assertEqual(lane.target, 14)
        self.assertTrue(has_arrived(lane))

    def test_way_back_uses_the_row_below(self) -> None:
        lane = create_lane(create_policy(LOOP), LAYOUT, EMPTY)
        cells = [arrow.end for arrow in lane.route]
        self.assertEqual(cells, [19, 18, 17, 16, 15, 10])

    def test_every_other_cell_has_an_arrow(self) -> None:
        lane = create_lane(create_policy(LOOP), LAYOUT, LOADED)
        cells = [arrow.start for arrow in lane.arrows]
        self.assertEqual(cells, [*range(14), *range(15, 25)])

    def test_stuck_courier_never_arrives(self) -> None:
        """A step into the wall ends the route in the same cell."""
        lane = create_lane(create_policy(STUCK), LAYOUT, EMPTY)
        self.assertEqual(lane.route, ((14, 14),))
        self.assertFalse(has_arrived(lane))

    def test_layout_is_solved_only_with_both_ways(self) -> None:
        for turns in (LOOP, SAME_ROW):
            self.assertTrue(is_solved(create_policy(turns), LAYOUT))
        self.assertFalse(is_solved(create_policy(STUCK), LAYOUT))

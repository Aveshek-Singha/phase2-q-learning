"""Check route selection and labels without looking at pixels."""
from unittest import TestCase

import numpy as np
from matplotlib.figure import Figure
from matplotlib.text import Annotation

from journey import Check, Layout, Trip
from route_plots import (
    describe_result, draw_routes, find_long_trip, label_places, label_visits,
    plot_route, plot_stage, select_stages,
)
from tests.constants import DOWN_RIGHT, GRID, SMALL, UP
from tests.layouts import travel
from tests.runs import train_once
from transport_eval import calculate_shortest

RUN = train_once(SMALL)


class Routes(TestCase):
    def test_example_route_is_as_long_as_any(self) -> None:
        trips = RUN.checks[0].trips
        longest = max(calculate_shortest(trip.layout) for trip in trips)
        example = find_long_trip(RUN.checks[0])
        self.assertEqual(calculate_shortest(example.layout), longest)
        self.assertEqual(example.layout, Layout(SMALL, 2, 0))

    def test_stages_start_untrained_and_end_at_the_last_check(self) -> None:
        checks = tuple(Check(number, ()) for number in range(7))
        episodes = tuple(check.episode for check in select_stages(checks))
        self.assertEqual(episodes, (0, 3, 6))
        self.assertEqual(select_stages(checks[:2]), checks[:2])

    def test_repeated_visits_share_one_label(self) -> None:
        self.assertEqual(label_visits((4, 9, 4), 4), "0, 2")
        self.assertEqual(label_visits((4, 9, 9, 9, 9), 9), "1–4")
        self.assertEqual(label_visits((4, 9, 4, 9, 4), 4), "0, 2, 4")

    def test_line_follows_columns_and_rows(self) -> None:
        layout = Layout(GRID, 12, 6)
        trip = Trip(layout, travel(layout, (UP, DOWN_RIGHT)))
        axis = Figure().add_subplot()
        plot_route(axis, trip)
        points = np.asarray(axis.lines[0].get_xydata()).tolist()
        self.assertEqual(points, [[1, 1], [1, 0], [2, 1]])

    def test_places_are_labeled_at_their_cells(self) -> None:
        axis = Figure().add_subplot()
        label_places(axis, Layout(GRID, 12, 6))
        labels = (text for text in axis.texts if isinstance(text, Annotation))
        places = {label.get_text(): label.xy for label in labels}
        expected = {"Start": (1, 1), "Item": (2, 2), "Goal": (4, 4)}
        self.assertEqual(places, expected)

    def test_stage_shows_steps_places_and_result(self) -> None:
        axis = Figure().add_subplot()
        layout = Layout(GRID, 12, 6)
        plot_stage(axis, Check(500, (Trip(layout, travel(layout, (UP,))),)))
        labels = [text.get_text() for text in axis.texts]
        self.assertEqual(labels, ["0", "1", "Start", "Item", "Goal"])
        self.assertIn("500 episodes", axis.get_title())

    def test_title_reports_success_only_after_delivery(self) -> None:
        layout = Layout(GRID, 12, 6)
        done = Trip(layout, travel(layout, (DOWN_RIGHT,) * 3))
        lost = Trip(layout, travel(layout, (UP,)))
        titles = (describe_result(500, done), describe_result(0, lost))
        self.assertEqual(titles[0], "500 episodes: delivered, moves: 3")
        self.assertEqual(titles[1], "0 episodes: not delivered, moves: 1")

    def test_route_figure_has_one_panel_per_stage(self) -> None:
        self.assertEqual(len(draw_routes(RUN).axes), 3)

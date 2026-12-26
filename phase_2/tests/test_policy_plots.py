"""Check the drawn arrows, dots and names of a scripted policy."""
from itertools import filterfalse
from unittest import TestCase

import numpy as np
from matplotlib.axes import Axes
from matplotlib.collections import QuadMesh
from matplotlib.colors import to_hex
from matplotlib.quiver import Quiver

from chart_axes import locate
from chart_data import Map
from fleet import Move
from policy_maps import create_arrow, is_stay, list_maps
from policy_plots import draw_policy
from rover_style import (
    LOAD_COLORS, LOAD_NAMES, NAME_OFFSETS, STATE_FILLS, STAY_NAME,
)
from tests.constants import FLEET
from tests.policies import CAREFUL

TITLES = [
    "Type A, lake dry", "Type A, lake flooded",
    "Type B, lake dry", "Type B, lake flooded",
]
FIGURE = draw_policy(FLEET, CAREFUL)
CHARTS = tuple(zip(FIGURE.axes, list_maps(FLEET, CAREFUL)))


def list_drives(chart: Map) -> tuple[Move, ...]:
    return tuple(filterfalse(is_stay, chart.moves))


def list_quivers(axis: Axes) -> list[Quiver]:
    return [item for item in axis.collections if isinstance(item, Quiver)]


def read_arrow(quiver: Quiver) -> list[float]:
    """Read where the arrow starts and how far it goes."""
    start = np.asarray(quiver.get_offsets()).ravel()
    return [*start, *np.ravel(quiver.U), *np.ravel(quiver.V)]


def read_color(quiver: Quiver) -> str:
    red, green, blue, _ = np.ravel(quiver.get_facecolor())
    return to_hex((red, green, blue))


def find_board(axis: Axes) -> QuadMesh:
    mesh, = (item for item in axis.collections if isinstance(item, QuadMesh))
    return mesh


class Policies(TestCase):
    def test_panels_name_the_type_and_the_state(self) -> None:
        self.assertEqual([axis.get_title() for axis in FIGURE.axes], TITLES)

    def test_every_move_has_an_arrow_or_a_dot(self) -> None:
        for axis, chart in CHARTS:
            moves = list_drives(chart)
            expected = [create_arrow(move, FLEET.size) for move in moves]
            arrows = [read_arrow(quiver) for quiver in list_quivers(axis)]
            np.testing.assert_allclose(arrows, expected)
            self.assertEqual(len(axis.lines), sum(map(is_stay, chart.moves)))

    def test_arrow_colors_show_the_load(self) -> None:
        for axis, chart in CHARTS:
            moves = list_drives(chart)
            loads = [LOAD_COLORS[move.start.has_sample] for move in moves]
            colors = [read_color(row) for row in list_quivers(axis)]
            self.assertEqual(colors, loads)

    def test_type_a_waits_beside_a_flooded_lake(self) -> None:
        dots = FIGURE.axes[1].lines
        points = [np.asarray(dot.get_xydata()).tolist() for dot in dots]
        self.assertEqual(points, [[[1, 2]], [[3, 2]]])
        colors = [dot.get_color() for dot in dots]
        self.assertEqual(colors, list(LOAD_COLORS.values()))

    def test_only_the_lake_cell_is_filled(self) -> None:
        for axis, chart in CHARTS:
            mesh = find_board(axis)
            cells = np.flatnonzero(np.asarray(mesh.get_array())).tolist()
            self.assertEqual(cells, [FLEET.lake])
            fill = STATE_FILLS[chart.panel.is_flooded]
            self.assertEqual(to_hex(mesh.cmap(1.0)), fill)

    def test_names_stand_beside_their_cells(self) -> None:
        for axis, (_, (kind, _), _) in CHARTS:
            cells = FLEET.pads[kind], FLEET.sites[kind], FLEET.lake
            points = [locate(cell, FLEET.size) for cell in cells]
            shown = [text.get_position() for text in axis.texts]
            places = np.subtract(shown, NAME_OFFSETS[kind])
            np.testing.assert_allclose(places, points)

    def test_places_and_marks_are_named(self) -> None:
        names = [text.get_text() for text in FIGURE.axes[0].texts]
        self.assertEqual(names, ["Pad", "Site", "Lake"])
        legend = [text.get_text() for text in FIGURE.legends[0].get_texts()]
        self.assertEqual(legend, [*LOAD_NAMES.values(), STAY_NAME])

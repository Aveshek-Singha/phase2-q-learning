"""Describe a test run of a frozen policy and what it measures."""
from typing import NamedTuple

from fleet import Kind, Mission, World
from settings import Rovers
from training import Counts
from values import Policy


class Case(NamedTuple):
    """One test run and the lake state in which it starts."""

    seed: int
    is_flooded: bool
    flip: float
    ticks: int


class Trial(NamedTuple):
    mission: Mission
    policy: Policy


class Scene(NamedTuple):
    """The lake while the rovers move, before it may flip."""

    lake: Rovers
    is_flooded: bool


class Activity(NamedTuple):
    """Entries and stays in the lake, split by its state.

    Crossings are trips through the lake both ways. Other trips are
    detours. Distance counts the cells travelled on finished trips.
    Waits cover all steps, also those of a trip still open at the end.
    """

    out_dry: int = 0
    out_flooded: int = 0
    back_dry: int = 0
    back_flooded: int = 0
    stay_dry: int = 0
    stay_flooded: int = 0
    crossings: int = 0
    detours: int = 0
    distance: int = 0
    waits: int = 0


class Route(NamedTuple):
    """The open trip. Previous is the cell before the present one.

    Crossed holds the loads carried straight through the lake.
    """

    previous: int
    crossed: frozenset[bool] = frozenset()
    distance: int = 0


class Track(NamedTuple):
    """The open trip of one rover and all it has done so far."""

    kind: Kind
    route: Route
    activity: Activity


class Survey(NamedTuple):
    world: World
    tracks: tuple[Track, ...]
    counts: Counts


# Whether the rover has a sample, then whether the lake is flooded.
ENTRIES = {
    (False, False): Activity(out_dry=1),
    (False, True): Activity(out_flooded=1),
    (True, False): Activity(back_dry=1),
    (True, True): Activity(back_flooded=1),
}
STAYS = {False: Activity(stay_dry=1), True: Activity(stay_flooded=1)}

"""Create the start of a shuttle run and the order of its turns."""
from collections.abc import Iterator
from random import Random

from rules import CELLS, COURIER_IDS, COURIERS
from shuttle import Courier, Ids, Layout, Place, Places, World
from validation import require


def create_courier(layout: Layout, place: Place) -> Courier:
    """A courier at A already holds an item. At B it holds none."""
    if place is Place.PICKUP:
        return Courier(layout.pickup, has_item=True)
    return Courier(layout.dropoff, has_item=False)


def check_layout(layout: Layout) -> None:
    is_on_grid = all(cell in range(CELLS) for cell in layout)
    require(is_on_grid, "location outside the grid")
    require(len(set(layout)) == len(layout), "A and B share a cell")


def create_world(layout: Layout, places: Places) -> World:
    check_layout(layout)
    require(len(places) == COURIERS, "number of couriers")
    couriers = (create_courier(layout, place) for place in places)
    return World(layout, tuple(couriers))


def draw_world(random: Random) -> World:
    """Pick two different locations and a start for each courier."""
    layout = Layout(*random.sample(range(CELLS), len(Layout._fields)))
    places = random.choices(tuple(Place), k=COURIERS)
    return create_world(layout, tuple(places))


def draw_order(random: Random) -> Ids:
    """Every courier acts once per round, in a new random order."""
    return tuple(random.sample(COURIER_IDS, COURIERS))


def draw_movers(random: Random, rounds: int) -> Iterator[int]:
    for _ in range(rounds):
        yield from draw_order(random)

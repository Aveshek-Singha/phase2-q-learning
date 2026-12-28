"""Share small worlds that are easy to work out by hand.

A is cell 10 and B is cell 14, at both ends of the middle row:

     0  1  2  3  4
     5  6  7  8  9
    10 11 12 13 14
    15 16 17 18 19
    20 21 22 23 24
"""
from directions import Direction
from settings import Rewards
from shuttle import Action, Courier, Couriers, Layout, Turn, World
from turns import take_turn

LOADED, EMPTY = True, False
EAST, WEST = Direction.EAST, Direction.WEST
LAYOUT = Layout(pickup=10, dropoff=14)
REWARDS = Rewards(move=-1, pickup=10, delivery=10, collision=-10)
LIMIT_REWARDS = REWARDS._replace(move=-2, collision=-15)
# Couriers that stay out of the way in the bottom row.
AWAY = Courier(20, LOADED)
PARKED = (AWAY, AWAY, AWAY)
# One step apart on the middle row, heading for each other.
OUTBOUND = Courier(11, LOADED)
RETURNING = Courier(12, EMPTY)
FIRST = 0


def place_couriers(*couriers: Courier) -> World:
    """Fill the world with parked couriers up to four."""
    missing = len(PARKED) + 1 - len(couriers)
    group: Couriers = couriers + PARKED[:missing]
    return World(LAYOUT, group)


def play(world: World, direction: Direction) -> Turn:
    """Let the first courier take one turn."""
    return take_turn(REWARDS, world, Action(FIRST, direction))

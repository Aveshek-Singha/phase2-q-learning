"""A picture with all actors for the tests."""
from film import Frame, Place, Plan
from shapes import Cell

# The ghosts stand in a row below Pac-Man.
GHOSTS = Place(33, 95), Place(63, 95), Place(93, 95), Place(123, 95)
WAY = Cell(0, 0), Cell(0, 1), Cell(1, 1)
PLAN = Plan("Move 7", frozenset({Cell(1, 1)}), WAY)
# Pac-Man is halfway between the first two cells.
FRAME = Frame(PLAN, (Place(48, 35), *GHOSTS))


def change_way(*way: Cell) -> Frame:
    return FRAME._replace(plan=PLAN._replace(way=way))

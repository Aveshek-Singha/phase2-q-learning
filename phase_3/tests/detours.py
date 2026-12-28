"""Name the turns that change the usual way of a courier.

The usual way of a courier without an item is west. Each entry gives
another direction for one cell of the layout in scenes.
"""
from directions import Direction

type Turns = dict[int, Direction]
# Back along the row below, so nobody meets.
LOOP: Turns = {14: Direction.SOUTH, 15: Direction.NORTH}
SAME_ROW: Turns = {}
# A courier at B walks into the wall forever.
STUCK: Turns = {14: Direction.EAST}

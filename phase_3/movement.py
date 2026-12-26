"""Move one courier and apply automatic pickup and delivery."""
from directions import OFFSETS, Direction
from rules import COURIER_IDS, SIZE
from shuttle import Action, Courier, Layout, Move, World
from validation import require


def shift(cell: int, direction: Direction) -> int:
    """A step into a wall is allowed and keeps the cell."""
    row, column = divmod(cell, SIZE)
    vertical, horizontal = OFFSETS[direction]
    target = row + vertical, column + horizontal
    is_inside = all(0 <= axis < SIZE for axis in target)
    return target[0] * SIZE + target[1] if is_inside else cell


def has_item_at(layout: Layout, courier: Courier, cell: int) -> bool:
    """Only the two locations change the load."""
    if cell == layout.pickup:
        return True
    if cell == layout.dropoff:
        return False
    return courier.has_item


def get_courier(world: World, number: int) -> Courier:
    require(number in COURIER_IDS, "courier number")
    return world.couriers[number]


def move_courier(world: World, action: Action) -> Move:
    require(action.direction in OFFSETS, "direction")
    start = get_courier(world, action.mover)
    cell = shift(start.cell, action.direction)
    has_item = has_item_at(world.layout, start, cell)
    return Move(action.mover, start, Courier(cell, has_item))


def has_collected(move: Move) -> bool:
    """The courier held no item before the move and holds one after."""
    return move.end.has_item > move.start.has_item


def has_delivered(move: Move) -> bool:
    """The courier held an item before the move and none after."""
    return move.start.has_item > move.end.has_item

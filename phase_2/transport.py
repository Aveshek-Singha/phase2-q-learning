"""Move the courier and apply automatic pickup and delivery."""
from configuration import BOARD
from directions import EIGHT
from grid import shift
from journey import Layout, PathState
from settings import MIN_BOARD_SIZE
from validation import require


def reset(layout: Layout) -> PathState:
    """Start an episode. A start on the item collects it for free."""
    check_layout(layout)
    is_pickup = layout.start == layout.item
    pickup = 0 if is_pickup else None
    return PathState((layout.start,), pickup, 0)


def check_layout(layout: Layout) -> None:
    require(layout.size >= MIN_BOARD_SIZE, "layout size")
    cells = range(layout.size ** 2)
    places = (layout.goal, layout.item, layout.start)
    require(all(place in cells for place in places), "layout cells")


def has_item(path: PathState) -> bool:
    return isinstance(path.pickup, int)


def is_delivered(layout: Layout, path: PathState) -> bool:
    return all((has_item(path), path.cells[-1] == layout.goal))


def encode(layout: Layout, path: PathState) -> int:
    """Number the state. Carrying states share one extra item code."""
    cells = layout.size ** 2
    item = cells if has_item(path) else layout.item
    return cells * item + path.cells[-1]


def move(layout: Layout, path: PathState, action: int) -> PathState:
    if is_delivered(layout, path):
        return path
    cell = shift(path.cells[-1], EIGHT[action], layout.size)
    pickup = collect(layout, path, cell)
    moved = PathState(path.cells + (cell,), pickup, path.reward)
    return moved._replace(reward=path.reward + gain(layout, path, moved))


def collect(layout: Layout, path: PathState, cell: int) -> int | None:
    if has_item(path):
        return path.pickup
    if cell == layout.item:
        return len(path.cells)
    return None


def gain(layout: Layout, before: PathState, after: PathState) -> int:
    """Score one move, given that the path before it was unfinished."""
    is_pickup = (has_item(before), has_item(after)) == (False, True)
    bonus = BOARD.pickup * is_pickup
    return BOARD.move + bonus + BOARD.delivery * is_delivered(layout, after)

"""Move the courier and apply automatic pickup and delivery."""
from directions import EIGHT, Offset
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
    board = layout.board
    require(board.size >= MIN_BOARD_SIZE, "layout size")
    cells = range(board.size ** 2)
    places = (board.goal, layout.item, layout.start)
    require(all(place in cells for place in places), "layout cells")


def has_item(path: PathState) -> bool:
    return isinstance(path.pickup, int)


def is_delivered(layout: Layout, path: PathState) -> bool:
    return all((has_item(path), path.cells[-1] == layout.board.goal))


def encode(layout: Layout, path: PathState) -> int:
    """Number the state. Carrying states share one extra item code."""
    cells = layout.board.size ** 2
    item = cells if has_item(path) else layout.item
    return cells * item + path.cells[-1]


def get_offset(action: int) -> Offset:
    require(action in range(len(EIGHT)), "action")
    return EIGHT[action]


def move(layout: Layout, path: PathState, action: int) -> PathState:
    offset = get_offset(action)
    if is_delivered(layout, path):
        return path
    cell = shift(path.cells[-1], offset, layout.board.size)
    return enter(layout, path, cell)


def enter(layout: Layout, path: PathState, cell: int) -> PathState:
    """Apply automatic pickup and delivery in the new cell."""
    pickup = collect(layout, path, cell)
    moved = PathState(path.cells + (cell,), pickup, path.reward)
    reward = path.reward + calculate_reward(layout, path, moved)
    return moved._replace(reward=reward)


def collect(layout: Layout, path: PathState, cell: int) -> int | None:
    if has_item(path):
        return path.pickup
    if cell == layout.item:
        return len(path.cells)
    return None


def calculate_reward(layout: Layout, old: PathState, new: PathState) -> int:
    """Score one move, given that the path before it was unfinished."""
    board = layout.board
    is_pickup = (has_item(old), has_item(new)) == (False, True)
    bonus = board.pickup * is_pickup
    return board.move + bonus + board.delivery * is_delivered(layout, new)

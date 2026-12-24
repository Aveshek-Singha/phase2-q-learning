from directions import Offset


def shift(cell: int, delta: Offset, size: int) -> int:
    row, column = divmod(cell, size)
    vertical, horizontal = row + delta[0], column + delta[1]
    is_inside = all(0 <= axis < size for axis in (vertical, horizontal))
    if is_inside:
        return vertical * size + horizontal
    return cell

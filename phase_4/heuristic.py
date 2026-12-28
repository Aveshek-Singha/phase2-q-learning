"""Estimate how many steps are left."""
from shapes import Cell


# This is the Manhattan distance. Each step changes the row or the
# column by 1, so the real way is never shorter than the estimate.
def estimate_steps(cell: Cell, goals: frozenset[Cell]) -> int:
    """The distance to the nearest goal if there were no walls."""
    return min(
        abs(cell.row - goal.row) + abs(cell.column - goal.column)
        for goal in goals
    )

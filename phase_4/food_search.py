"""Search a safe way to the nearest food through space and time."""
from typing import NamedTuple

from heuristic import estimate_steps
from safety import has_escape, list_safe_steps
from shapes import Cell
from world import Limits, Visit, World


class FoodSearch(NamedTuple):
    """The task for A* as long as there is food left."""

    world: World
    start: Visit
    food: frozenset[Cell]
    limits: Limits

    def list_steps(self, node: Visit) -> tuple[Visit, ...]:
        """The search ends at the horizon if it finds nothing."""
        ticks = node.tick - self.start.tick
        is_in_reach = ticks < self.limits.horizon
        return list_safe_steps(self.world, node) if is_in_reach else ()

    def estimate_cost(self, node: Visit) -> int:
        return estimate_steps(node.cell, self.food)

    def is_goal(self, node: Visit) -> bool:
        """Food in a trap does not count."""
        if node.cell in self.food:
            return self.is_safe_target(node)
        return False

    def is_last_food(self) -> bool:
        """The game ends with the last food, so nothing follows."""
        return len(self.food) == 1

    def is_safe_target(self, node: Visit) -> bool:
        if self.is_last_food():
            return True
        visits = frozenset({node})
        return has_escape(self.world, visits, self.limits.escape)

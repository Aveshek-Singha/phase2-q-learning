"""Find head-on collisions after a move.

A and B are safe. Everywhere else the load of the mover stays the same,
so its own old state never counts as an opponent.
"""
from shuttle import Ids, Move, World


def list_hits(world: World, move: Move) -> Ids:
    """Find couriers in the same cell that head the other way."""
    if move.end.cell in world.layout:
        return ()
    opponent = move.end._replace(has_item=not move.end.has_item)
    pairs = enumerate(world.couriers)
    return tuple(number for number, other in pairs if other == opponent)

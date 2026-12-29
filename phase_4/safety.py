"""Keep Pac-Man away from all ghosts, now and in the next ticks."""
from collections.abc import Iterator

from contact import has_contact
from geometry import place_actor
from motion import Motion
from world import Visit, World


def list_ghost_motions(world: World, tick: int) -> Iterator[Motion]:
    """The movements of all ghosts between this tick and the next."""
    return (Motion(track[tick], track[tick + 1]) for track in world.tracks)


def is_safe(world: World, start: Visit, end: Visit) -> bool:
    step = Motion(place_actor(start.cell), place_actor(end.cell))
    ghosts = list_ghost_motions(world, start.tick)
    for ghost in ghosts:
        if has_contact(step, ghost):
            return False
    return True


def list_safe_steps(world: World, visit: Visit) -> tuple[Visit, ...]:
    exits = world.maze.exits[visit.cell]
    steps = (Visit(cell, visit.tick + 1) for cell in exits)
    return tuple(step for step in steps if is_safe(world, visit, step))


def has_escape(world: World, visits: frozenset[Visit], moves: int) -> bool:
    """Whether a safe way with this many moves starts at a visit."""
    if moves == 0:
        return len(visits) > 0
    steps = (list_safe_steps(world, visit) for visit in visits)
    return has_escape(world, frozenset().union(*steps), moves - 1)
